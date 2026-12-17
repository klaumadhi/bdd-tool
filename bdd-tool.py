# bdd-tool.py: finds Given and When steps in BDD scenarios that can be removed without changing the result.
# Every step is hidden on its own: if the scenario still passes, the step is "redundant", otherwise "not redundant".
# Then a group search finds steps that can be removed together: with up to 4 Given/When steps every set is tried (the
# largest group); with more steps ddmin [ZH02] and a pair check (not always the largest one).
#
# The order of the work:
#   1. copy the project into a temp folder (the real project is never changed)
#   2. read every feature file with the Gherkin parser
#   3. for every scenario, run alone:
#        baseline  run it unchanged 3 times; it must give the same result every time (otherwise it is flaky) and pass
#        alone     hide one Given/When step at a time; same result -> redundant; otherwise say what broke
#        group     up to 4 steps: every set, the largest first (exact search); more steps: ddmin + pair check, so that
#                  no single step or pair can join
#        coverage  (--coverage, Behave and Cucumber-JVM) the product lines that run only because of a redundant step or
#                  the group: weak or strong
#        mutation  (--mutation, Cucumber-JVM) small faults put into the product code: does the scenario still find them
#                  without the step?
#   4. print the report and save it: reports/<name>.txt, and the coding sheet reports/<name>.csv
#      (--coverage: also reports/<name>_coverage.csv; --mutation: also reports/<name>_mutants.csv)
#   The coverage and the mutation are in two other files next to this one: bdd_coverage.py and bdd_mutation.py.

# Files that are not written in English are not tested, and a test run that takes longer than --timeout is stopped.
# Files that cannot be read (the Gherkin parser stops, or there is no Feature) are not tested either; the report names them.
# Four frameworks: Behave (Python), Cucumber.js (JavaScript), Cucumber-JVM (Java) and Cucumber-Ruby (Ruby). Only run(),
# read_cucumber_json() and the setup in main() know the framework; reading the feature files, hiding steps, ddmin and
# the report are the same for all four, because all four use the same Gherkin language.


# Usage:  bdd-tool PROJECT                      (bdd-tool.cmd starts this file with the tool's Python)
#   or:   python bdd-tool.py PROJECT [ONE_FEATURE_FILE_OR_FOLDER] [--timeout SECONDS]
# The tool finds the rest by itself: the framework, the program that runs the tests (the project's Python, node,
# java or ruby)

import argparse
import csv
import itertools
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from collections import Counter, namedtuple
from pathlib import Path

from gherkin.errors import ParserError
from gherkin.parser import Parser

# the two other parts of the tool, in the folder of this file (it is put first in sys.path, so that they are found
# also when Python runs with -I)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bdd_coverage                    # --coverage: the product lines a step runs (Behave and Cucumber-JVM)
import bdd_mutation                    # --mutation: small faults in the product code (Cucumber-JVM)
from bdd_coverage import COV_COLUMNS, COV_ROWS, COVER, coverage_of, coverage_setup, coverage_text, covered_lines
from bdd_mutation import MUT_COLUMNS, MUT_ROWS, mutants_of

# the parser
KEYWORD = {"Context": "Given ", "Action": "When ", "Outcome": "Then "}
RUNS = 0                # Conuts for Behave runs
SECONDS = 0.0           # time spent in Behave runs (the cost for RQ2)
BASELINE_RUNS = 3       # how often the unchanged scenario is run (--baseline-runs); different results mean it is flaky
EXACT_MAX = 4           # up to this many Given/When steps the group search tries every set (--exact-max); more: ddmin
MAVEN_PLACES = [r"C:\gh\tools\maven\bin"]   # where Maven is on this computer, because it is not in PATH (add others)
RUBY_PLACES = [r"C:\gh\tools\ruby34\bin"]   # where Ruby is on this computer, because it is not in PATH (add others)
TEMP_FOLDER = Path(__file__).resolve().parent / "temp"   # the copies of the projects go here (--temp for another folder)
OUTPUT = None
ARGS = None             # the command-line options, read in main()
CUKE_CONFIG = None      # Cucumber.js only: the config file the tool writes into the copy (see cucumber_config)
JAVA_ARGS = []          # Cucumber-JVM only: the Java options and the glue packages (see cucumber_jvm_setup)
CUKE_BIN = None         # Cucumber-Ruby only: the cucumber program in the project's gems (started without bundle exec)
RUN_ENV = {}            # extra settings for every test run (see main). Cucumber-Ruby: where Bundler finds the project's
                        # gems, and Ruby first in PATH. Behave: PYTHONPATH, so that Behave finds the tool's report writer
SHEET = []              # the coding sheet: one row per checked step (the summary counts its rows)
UNITS = []              # one "left out?" (True or False) per scenario
SKIPPED = []            # the files that are not tested because they are not written in English
UNREADABLE = []         # the files that are not tested because they cannot be read (the Gherkin parser stops, no Feature)
COST = {}               # runs and seconds per phase, for the whole run (RQ2)
COLUMNS = ["project", "feature", "scenario_line", "scenario", "line", "keyword", "text", "verdict",
           "in_group", "kind", "reason", "search", "all_hidden_passes", "coverage", "lost_lines", "mutants_found",
           "mutants_lost", "code", "theme", "note"]

# what one Behave run gives back:
#   statuses  the status of every scenario that ran, e.g. ('passed',)
#   broke     the first step that broke: (its line, "fails" or "crashes", the message, the line of its scenario), or None
#   lines     --coverage only: the product lines that ran, as "path:line" (the path relative to the copy); else None
Result = namedtuple("Result", "statuses broke lines", defaults=(None,))


# prints and writes the report
def show(text=""):
    print(text)
    OUTPUT.write(text + "\n")
    OUTPUT.flush()


# deletes a temp folder. Cucumber-Ruby copies .git, and Git keeps its pack files read-only: rmtree cannot delete
# those, so they are made writable first (otherwise they are left behind in the temp folder)
def remove_folder(folder):
    def writable(func, path, _):
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except OSError:
            pass                                        # e.g. a file that another program still has open
    shutil.rmtree(folder, onerror=writable)


# writes a text into the feature file of the copy
def write(copy, feature, content):
    with open(os.path.join(copy, feature), "w", encoding="utf-8", newline="") as fh:
        fh.write(content)


# the lines that belong to a step and are hidden with it: the rows of its data table, or its doc string from """ to """
def extra_lines(s, lines):
    if "dataTable" in s:
        return [r["location"]["line"] for r in s["dataTable"]["rows"]]
    if "docString" in s:
        start, mark = s["docString"]["location"]["line"], s["docString"]["delimiter"]
        end = next(n for n in range(start + 1, len(lines) + 1) if lines[n - 1].strip() == mark)   # the closing """
        return list(range(start, end + 1))
    return []


# describes every step of a Background or Scenario (lines: the lines of the file)
def steps_of(block, lines):
    steps, kind = [], "Context"
    for s in block["steps"]:
        # And, But take the kind of the step before them
        kind = s["keywordType"] if s["keywordType"] in KEYWORD else kind
        steps.append({
            "line": s["location"]["line"],
            "keyword": s["keyword"],
            "text": s["text"],
            "kind": kind,
            "conjunction": s["keywordType"] not in KEYWORD,                    # True for And, But and *
            "extra": extra_lines(s, lines),              # its data table or doc string: hidden together with the step
            "removable": kind in ("Context", "Action"),  # only Given and When are tried
        })
    return steps


#Reading the .feature file,  one entry per scenario
# every scenario: its name, its line, the lines to run and its steps (the Background steps first)
def scenarios(text):
    found, lines = [], text.split("\n")

    # children: of the Feature, or of a Rule; background: the Background steps that come before (the Feature's)
    def walk(children, background):
        for child in children:
            if "background" in child:
                background = background + steps_of(child["background"], lines)
            elif "rule" in child:
                # a Rule: block has its own scenarios and maybe its own Background (after the Feature's Background)
                walk(child["rule"]["children"], background)
            elif "scenario" in child:
                sc = child["scenario"]
                # an outline runs with all its example rows, a normal scenario with its own line
                rows = [r["location"]["line"] for ex in sc.get("examples", []) for r in ex.get("tableBody", [])]
                found.append({"name": sc["name"], "line": sc["location"]["line"],
                              "lines": rows or [sc["location"]["line"]], "steps": background + steps_of(sc, lines)})
    walk(Parser().parse(text)["feature"]["children"], [])
    return found


# the file text with the steps on the lines in "hidden" turned into comments (empty: nothing hidden); line numbers stay the same
def variant(text, steps, hidden):
    lines = text.split("\n")
    for i, s in enumerate(steps):
        if s["line"] in hidden:
            for n in [s["line"]] + s["extra"]:           # the step and its data table or doc string
                lines[n - 1] = "# " + lines[n - 1]
        elif s["conjunction"] and i > 0 and steps[i - 1]["line"] in hidden:
            # the step this And/But belongs to is hidden, so it gets its real keyword
            lines[s["line"] - 1] = lines[s["line"] - 1].replace(s["keyword"], KEYWORD[s["kind"]], 1)
    return "\n".join(lines)


# Behave only: the report writer the tool gives Behave (main writes it into the temp folder). It writes Behave's own
# JSON report, but it also keeps the error message of a step that crashes: Behave 1.3 calls a crash "error", and its
# JSON report keeps the message only for "failed", so the report said only "line 27 crashes" without the error.
# (Behave 1.2.6 and 1.4 have the same JSON writer, so this works for them too.)
BEHAVE_FORMATTER = '''from behave.formatter.json import JSONFormatter


class Formatter(JSONFormatter):
    def result(self, step):
        index = self._step_index
        JSONFormatter.result(self, step)
        result = self.current_feature_element["steps"][index]["result"]
        if step.error_message and "error_message" not in result:
            result["error_message"] = step.error_message.splitlines()
'''


# run Behave, each scenario , write report
# (or Cucumber.js / Cucumber-JVM / Cucumber-Ruby: only the command and the reading of the report are different;
#  runner = the project's Python, node, java or ruby)
def run(copy, runner, targets, report, cover=False):
    global RUNS, SECONDS
    RUNS += 1
    # a new report file for every run, so the report of an earlier run is never read
    # (after the timer stops a run, Windows can still lock its file for a moment)
    out = "%s_%d" % (report, RUNS)                      # cover=True (--coverage): the coverage data get this name too
    report = out + ".json"
    # the report path is given relative to the copy: Cucumber could read the ":" in "C:\..." as a separator
    relative = os.path.relpath(report, copy)
    env = dict(os.environ, PYTHONUTF8="1", **RUN_ENV)
    if ARGS.framework == "cucumber-js":
        cli = os.path.join(copy, "node_modules", "@cucumber", "cucumber", "bin", "cucumber.js")
        cmd = [runner, cli, "--format", "json:" + relative] + (["--config", CUKE_CONFIG] if CUKE_CONFIG else []) + targets
    elif ARGS.framework == "cucumber-jvm":
        # cover: the JaCoCo agent watches the classes of the product's packages and writes what ran into a file
        agent = ["-javaagent:%s=destfile=%s.exec,includes=%s" % (COVER["agent"], out, COVER["includes"])] if cover else []
        cmd = [runner] + agent + JAVA_ARGS + ["--plugin", "json:" + relative] + targets
    elif ARGS.framework == "cucumber-ruby":
        # Bundler starts Cucumber with the gem versions of the project's Gemfile.lock. "ruby -rbundler/setup" does the
        # same as "bundle exec" without its extra start-up (about 14% faster), so CUKE_BIN is used when it was found
        start = [runner, "-rbundler/setup", CUKE_BIN] if CUKE_BIN else [runner, "-S", "bundle", "exec", "cucumber"]
        cmd = start + ["--no-color", "--format", "json", "--out", relative] + targets
    else:
        # cover: coverage.py starts Behave; the project's own coverage settings are not used (an empty settings file)
        start = [runner, "-m", "coverage", "run", "--rcfile", COVER["rcfile"], "--data-file", out + ".coverage",
                 "--include", os.path.join(copy, "*")] if cover else [runner]
        cmd = start + ["-m", "behave", "--no-color", "-f", "bddtool_json:Formatter", "-o", report] + targets
    started = time.perf_counter()                       # stopwatch around the Behave run
    timed_out = False
    try:
        subprocess.run(cmd, cwd=copy, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=ARGS.timeout)
    except subprocess.TimeoutExpired:                   # the timer: a step hangs, so Behave is stopped
        timed_out = True
    lines = covered_lines(copy, runner, out) if cover and not timed_out else None
    SECONDS += time.perf_counter() - started            # with coverage: also the time to read the coverage
    if timed_out:
        return Result(("timed out",), None)
    # no report: Behave crashed
    if not os.path.exists(report) or os.path.getsize(report) == 0:
        return Result((), None, lines)
    data = json.loads(Path(report).read_text(encoding="utf-8"))
    os.remove(report)
    if ARGS.framework != "behave":
        return read_cucumber_json(data)._replace(lines=lines)
    # Behave lists the scenarios it did not run as "skipped",
    ran = [el for f in data for el in f.get("elements", [])
           if el.get("type") == "scenario" and el.get("status") != "skipped"]
    return Result(tuple(el.get("status") for el in ran), first_broken_step(ran), lines)


# Cucumber.js and Cucumber-JVM write the same kind of report ("Cucumber JSON"); this reads it into the same Result
# as Behave. The report has no status per scenario, so it is worked out from the steps. Cucumber-JVM lists the
# Background steps as an element of their own before each scenario, and the Before/After hooks next to the steps;
# Cucumber.js lists both inside the steps. Either way they belong to the scenario, so a failing hook breaks it too.
# Cucumber-Ruby writes the same report as Cucumber-JVM. Its checks use RSpec (ExpectationNotMetError) or Minitest.
def read_cucumber_json(data):
    statuses, broke, background = [], None, []
    for el in [el for f in data for el in f.get("elements", [])]:
        if el.get("type") == "background":
            background = el.get("steps", [])
            continue
        if el.get("type") != "scenario":
            continue
        steps = el.get("before", []) + background + el.get("steps", []) + el.get("after", [])
        background = []
        states = [st.get("result", {}).get("status") for st in steps]
        statuses.append(next((s for s in ("failed", "undefined", "pending", "ambiguous") if s in states),
                             "passed" if all(s == "passed" for s in states) else "skipped"))
        for st in steps:
            result = st.get("result", {})
            if broke is None and result.get("status") in ("failed", "undefined", "pending", "ambiguous"):
                message = result.get("error_message") or ""
                # Cucumber says "failed" for a false check and for a crash: an AssertionError means a check failed
                how = ("is undefined" if result["status"] != "failed" else
                       "fails" if re.search(r"AssertionError|AssertionFailedError|expect\(|ExpectationNotMetError|"
                                            r"Minitest::Assertion", message) else "crashes")
                broke = (st.get("line", el["line"]), how, short(message), el["line"])
    return Result(tuple(statuses), broke)


# Cucumber-JVM: compiles the copy once with Maven and writes the Java options into a file (the class path can be
# longer than Windows allows on a command line). Maven runs offline (-o): the project must have been built once,
# so its libraries are in the local Maven folder; nothing is downloaded. Glue = the packages with step definitions.
def cucumber_jvm_setup(copy, temp):
    cp_file = os.path.join(temp, "classpath.txt")
    done = subprocess.run([ARGS.maven, "-q", "-o", "test-compile", "dependency:build-classpath", "-Dmdep.outputFile=" + cp_file,
                           "-Dmdep.includeScope=test"], cwd=copy, capture_output=True, text=True, errors="replace")
    if done.returncode != 0 or not os.path.exists(cp_file):
        sys.exit("Maven could not build the project (run  mvn test-compile  in it once):\n" + done.stdout[-1500:])
    paths = [os.path.join(copy, "target", "test-classes"), os.path.join(copy, "target", "classes")]
    paths += Path(cp_file).read_text(encoding="utf-8").strip().split(os.pathsep)
    argfile = os.path.join(temp, "java_args.txt")
    # -XX:TieredStopAtLevel=1: the JVM uses only its fast compiler, so a short run starts about 20% faster
    Path(argfile).write_text('-cp "%s"\n-Dcucumber.publish.quiet=true\n-XX:TieredStopAtLevel=1\n'
                             % os.pathsep.join(p.replace("\\", "/") for p in paths if p), encoding="utf-8")
    glue = set(ARGS.glue or [])     # --glue PACKAGE: the step code is only taken from these packages
    for f in Path(copy, "src", "test").rglob("*.java") if not ARGS.glue else []:
        code = f.read_text(encoding="utf-8", errors="replace")
        package = re.search(r"^package\s+([\w.]+)\s*;", code, re.M)
        if "io.cucumber.java" in code and package:
            glue.add(package.group(1))
    return ["@" + argfile, "io.cucumber.core.cli.Main"] + [x for g in sorted(glue) for x in ("--glue", g)]


# Cucumber.js: a project's config can list all feature files ("paths"); then "file:line" would still run all of them.
# So the tool writes its own config into the copy: the project's default profile without paths and formats.
def cucumber_config(copy):
    for name in ("cucumber.js", "cucumber.cjs", "cucumber.mjs", "cucumber.json"):
        if os.path.exists(os.path.join(copy, name)):
            attr = " with { type: 'json' }" if name.endswith(".json") else ""
            Path(copy, "bddtool.config.mjs").write_text(
                "import cfg from './%s'%s;\n" % (name, attr) +
                "const profile = cfg && typeof cfg.default === 'object' && !Array.isArray(cfg.default) ? cfg.default : cfg;\n"
                "export default { ...profile, paths: [], format: [] };\n", encoding="utf-8")
            return "bddtool.config.mjs"
    return None


# the first step that broke: (its line, how it broke, the message, the line of its scenario), or None
def first_broken_step(ran):
    for el in ran:
        for st in el.get("steps", []):
            result = st.get("result", {})
            status = result.get("status")
            if status in ("failed", "error", "undefined"):
                message = result.get("error_message") or ""
                message = "\n".join(message) if isinstance(message, list) else message
                # Behave 1.2.6 puts the captured output (print, logging) after the error: it is not part of the error
                message = re.split(r"^Captured (?:stdout|stderr|logging):", message, maxsplit=1, flags=re.M)[0]
                # Behave 1.3 says "error" for a crash; Behave 1.2.6 says "failed" and shows a Python traceback
                crashed = status == "error" or ("Traceback" in message and "Assert" not in message)
                how = "crashes" if crashed else "is undefined" if status == "undefined" else "fails"
                return int(st["location"].split(":")[-1]), how, short(message), int(el["location"].split(":")[-1])
    return None


# the most useful line of an error message: for a Python traceback its last line (the error),
# otherwise the first line with text, without "ASSERT FAILED:"
def short(message):
    lines = [l.strip() for l in message.splitlines() if any(ch.isalnum() for ch in l)]
    lines = lines[-1:] if "Traceback" in message else lines
    lines = [re.sub(r"^(ASSERT FAILED:|ASSERTION FAILED:|Assertion Failed:)\s*", "", l) for l in lines]
    return next((l[:150] for l in lines if l), "")


# why the Gherkin parser cannot read a file, short: "line 187: unexpected 'and bindings ...' (and 2 more)"
def parser_error(error):
    found = re.findall(r"^\((\d+):\d+\): (.*)$", str(error), re.M)       # one "(line:column): text" per problem
    if not found:
        return short(str(error))
    line, text = found[0]
    got = re.search(r"got '(.*)'$", text)
    text = "line %s: %s" % (line, "unexpected '%s'" % got.group(1)[:80] if got else text[:100])
    return text + (" (and %d more)" % (len(found) - 1) if len(found) > 1 else "")


# what changed when a step was hidden 
#   check fails    a Then step fails: what the step does is checked
#   check crashes  a Then step crashes: the check reads something the step creates
#   step breaks    a later Given/When step breaks: another step needs this one
#   time out       the run hangs and is stopped by the timer
#   other          anything else (a step is undefined, the file cannot run, other scenarios ran)
def kind_of(result, baseline, kinds):
    if result.statuses == baseline:
        return "same"
    if result.statuses == ("timed out",):
        return "time out"
    if result.broke is None or len(result.statuses) != len(baseline) or result.broke[1] == "is undefined":
        return "other"
    line, how = result.broke[0], result.broke[1]
    if kinds.get(line) == "Outcome":
        return "check fails" if how == "fails" else "check crashes"
    return "step breaks"


# why a run broke: "line 12 fails: the order total is 14.00"
def reason(result):
    if result.statuses == ("timed out",):
        return "the run hangs and was stopped after %d s" % ARGS.timeout
    if result.broke is None:
        return "the result is %s" % (result.statuses,)
    line, how, message, _ = result.broke
    return "line %d %s%s" % (line, how, ": " + message if message else "")


# ddmin [ZH02]: a short list of steps that must STAY so that keeps_passing(kept) is still true.
# It first tries to keep only one part of the steps, then to drop one part; if nothing works it uses smaller parts.
# At the end no kept step can be dropped alone (1-minimal); not always the largest group, as hiding is not monotonic.
def ddmin(steps, keeps_passing):
    if keeps_passing([]):                        # every step can go
        return []
    n = 2
    while len(steps) >= 2:
        size = len(steps)
        n = min(n, size)
        parts = [steps[i * size // n:(i + 1) * size // n] for i in range(n)]
        for part in parts:                       # keep only this part
            if keeps_passing(part):
                steps, n = part, 2
                break
        else:
            for part in parts:                   # keep everything except this part
                rest = [s for s in steps if s not in part]
                if keeps_passing(rest):
                    steps, n = rest, max(n - 1, 2)
                    break
            else:
                if n >= size:                    # the parts are single steps already: done
                    break
                n = min(size, 2 * n)             # nothing worked: try smaller parts
    return steps


# the group search: ddmin, then a pair check. Because hiding steps is not monotonic, ddmin can miss two kept steps
# that can only be hidden together (quizzer: "has logged in" + "the session has expired"; each alone breaks the
# scenario, both together keep its result). So every pair of kept steps is tried too; if a pair can go, ddmin runs
# again on the rest. The kept steps are then 2-minimal: no single kept step and no pair of them can join the group.
def group_search(steps, keeps_passing):
    keep = ddmin(steps, keeps_passing)
    while True:
        pair = next((p for p in itertools.combinations(keep, 2)
                     if keeps_passing([k for k in keep if k not in p])), None)
        if pair is None:
            return keep
        keep = ddmin([k for k in keep if k not in pair], keeps_passing)


# the exact search: the largest group of steps that can be hidden together. It tries all steps first, then every set
# with one step less, and so on; the first set that keeps the result is the group (the sets of one step are known from
# the "alone" phase, so they cost no run). It needs no assumption about the steps (hiding steps is not monotonic), but a
# scenario with n steps can need 2^n - 1 sets, so it is used only up to EXACT_MAX steps (4 steps: at most 11 new runs).
# Gives the steps that must stay, like group_search.
def exact_search(steps, keeps_passing):
    for size in range(len(steps), 0, -1):
        for hidden in itertools.combinations(steps, size):
            kept = [s for s in steps if s not in hidden]
            if keeps_passing(kept):
                return kept
    return list(steps)


# the summary at the end of the report, from "=== ..." to "cost: ...": everything is counted from the rows of the
# sheets. counts: [scenarios, analysed, left out]
def summary_lines(counts, rows, cov_rows, mut_rows, skipped, unreadable, cost):
    alone = sum(r["verdict"] == "redundant" for r in rows)
    out = ["", "=== %d scenarios, %d analysed, %d left out" % tuple(counts),
           "%d steps checked, %d redundant alone, %d not redundant, %d removable together"
           % (len(rows), alone, len(rows) - alone, sum(r["in_group"] == "yes" for r in rows))]
    kinds = Counter(r["kind"] for r in rows if r["verdict"] == "not redundant")
    if kinds:
        out.append("why the needed steps are needed: " + ", ".join("%d %s" % (n, k) for k, n in kinds.most_common()))
    scenarios = {(r["feature"], str(r["scenario_line"])): r for r in rows}
    searches = Counter(r.get("search") for r in scenarios.values())
    if searches["exact"] or searches["ddmin+pairs"]:
        out.append("group search: %d scenarios with the exact search (every set tried: the largest group), %d with ddmin + "
                   "pair check (more Given/When steps)" % (searches["exact"], searches["ddmin+pairs"]))
    weak = sum(r.get("all_hidden_passes") == "yes" for r in scenarios.values())
    if weak:
        out.append("%d scenario%s with every Given and When hidden (a weak check, or no Then step)"
                   % (weak, " still passes" if weak == 1 else "s still pass"))

    def verdicts(rs):
        c = Counter(r["coverage"] for r in rs)
        return ", ".join("%d %s" % (c[k], k) for k in ("strong", "weak", "not measurable", "not measured") if c[k]) or "-"
    if cov_rows:
        steps = [r for r in cov_rows if r["hidden"].startswith("step")]
        groups = [r for r in cov_rows if r["hidden"].startswith("group")]
        out.append("coverage: %d redundant steps: %s; %d groups: %s"
                   % (len(steps), verdicts(steps), len(groups), verdicts(groups)))
    if mut_rows:
        mutants = {(r["feature"], str(r["scenario_line"]), r["mutated"]): r["found_unchanged"] for r in mut_rows}

        def lost(kind):
            rs = [r for r in mut_rows if r["hidden"].startswith(kind) and r["found_unchanged"] == "yes"]
            return "%d of %d" % (sum(r["detection_lost"] == "yes" for r in rs), len(rs))
        out.append("mutation: %d mutants, %d found by the unchanged scenario; finds lost without a redundant step: %s, "
                   "without the group: %s" % (len(mutants), sum(v == "yes" for v in mutants.values()), lost("step"),
                                              lost("group")))
    if skipped:
        out += ["", "not tested, not written in English: " + ", ".join(skipped)]
    if unreadable:
        out += ["", "not tested, cannot be read: " + ", ".join(unreadable)]
    return out + ["", "cost: " + cost_text(cost)]


# writes one sheet (utf-8-sig, so that Excel shows every character right)
def write_sheet(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


# "line 6" or "lines 5, 6 and 17"
def lines_text(numbers):
    numbers = [str(n) for n in numbers]
    return "line " + numbers[0] if len(numbers) == 1 else "lines " + ", ".join(numbers[:-1]) + " and " + numbers[-1]


# "3 runs 1.1 s baseline, 6 runs 2.2 s alone, ..."
def cost_text(cost):
    return ", ".join("%d runs %.1f s %s" % (runs, secs, phase) for phase, (runs, secs) in cost.items()) or "no runs"


# analyses one scenario alone; prints one line per Given/When step
def analyze(copy, runner, feature, text, unit, kinds, report):
    steps = unit["steps"]
    results, cost = {}, {}
    start = [RUNS, SECONDS]

    # what is the result if these lines are hidden? every combination is run only once (results remembers it)
    def outcome(hidden):
        key = frozenset(hidden)
        if key not in results:
            write(copy, feature, variant(text, steps, key))
            results[key] = run(copy, runner, unit["targets"], report)
        return results[key]

    # notes how many runs and seconds one phase needed (RQ2), for this unit and for the whole run
    def phase(name):
        cost[name] = (RUNS - start[0], SECONDS - start[1])
        runs, secs = COST.get(name, (0, 0.0))
        COST[name] = (runs + cost[name][0], secs + cost[name][1])
        start[0], start[1] = RUNS, SECONDS

    # a scenario that cannot be analysed: say why, and count it as left out
    def left_out(why):
        show("  " + why)
        UNITS.append(True)

    show("\n%s:%d  %s" % (feature, unit["line"], unit["name"]))
    candidates = [s["line"] for s in steps if s["removable"]]

    # 1. baseline: run it unchanged (BASELINE_RUNS times, default 3); it must give the same result every time
    write(copy, feature, text)
    tries = [run(copy, runner, unit["targets"], report) for _ in range(BASELINE_RUNS)]
    results[frozenset()] = tries[0]
    baseline = tries[0].statuses
    phase("baseline")
    if ("timed out",) in [t.statuses for t in tries]:
        return left_out("left out: a run took longer than %d s (use --timeout to allow more)" % ARGS.timeout)
    if any(t.statuses != baseline for t in tries):
        return left_out("left out: flaky, the %d runs gave %s" % (BASELINE_RUNS, ", ".join(str(t.statuses) for t in tries)))
    if not baseline or any(status != "passed" for status in baseline):
        return left_out("left out: does not pass when run alone %s" % (baseline,))
    UNITS.append(False)
    if ARGS.baseline_only:                          # the flakiness check (--baseline-only): nothing is hidden
        show("  passes, the same result in all %d runs" % BASELINE_RUNS)
        return show("  cost: " + cost_text(cost))

    # 2. hide one step at a time if same result as the baseline -> redundant, otherwise not redundant
    alone = [c for c in candidates if outcome([c]).statuses == baseline]
    phase("alone")

    # 3. together: the group search finds the steps that must stay; all the others can be hidden at the same time.
    #    Up to EXACT_MAX steps it tries every set (exact search: the largest group), with more steps ddmin + pair check
    search = "exact" if len(candidates) <= EXACT_MAX else "ddmin+pairs"
    keep = (exact_search if search == "exact" else group_search)(
        candidates, lambda kept: outcome([c for c in candidates if c not in kept]).statuses == baseline)
    together = [c for c in candidates if c not in keep]
    phase("groups")
    # still the same result with every Given and When hidden (the group search ran this already, so no extra run):
    # the Then steps may only check that something did NOT happen, or accept any error (a weak check)
    all_hidden = bool(candidates) and outcome(candidates).statuses == baseline

    # 4. --coverage and --mutation, only for a scenario with a finding: each redundant step alone, and the group
    variants = [("step %d" % c, (c,)) for c in alone]
    variants += [("group " + " ".join(map(str, together)), tuple(together))] if len(together) > 1 else []
    measured, mutation = {}, None
    if ARGS.coverage and variants:
        covered, measured = coverage_of(copy, runner, feature, text, unit, baseline, variants, report)
        phase("coverage")
        COV_ROWS.extend({"project": ARGS.project_name, "feature": feature, "scenario_line": unit["line"], "hidden": name,
                         "coverage": verdict, "covered_lines": len(covered), "lost_lines": len(lost), "lost": " ".join(lost)}
                        for name, (verdict, lost) in measured.items())
        if ARGS.mutation and covered:
            mutation = mutants_of(copy, runner, feature, text, unit, baseline, variants, measured, covered, report)
            phase("mutation")

    # 5. one line per step in the report, and one row per step in the coding sheet
    for s in steps:
        if not s["removable"]:
            continue
        c = s["line"]
        verdict = "redundant" if c in alone else "not redundant"
        show("  line %3d  %-13s  %s%s" % (c, verdict, s["keyword"], s["text"]))
        kind, why = "same", ""
        if c not in alone:
            kind, why = kind_of(outcome([c]), baseline, kinds), reason(outcome([c]))
            show("            without it, %s  [%s]" % (why, kind))
        cov, lost = measured.get("step %d" % c, ("", []))
        if cov:
            show("            coverage: " + coverage_text(cov, lost, "it"))
        found, missed = "", ""
        if mutation and cov in ("strong", "weak"):
            found, missed = mutation[1], mutation[2]["step %d" % c]
            show("            mutants: without it the scenario misses %d of the %d it finds (%d made)"
                 % (missed, found, mutation[0]))
        SHEET.append({"project": ARGS.project_name, "feature": feature, "scenario_line": unit["line"],
                      "scenario": unit["name"], "line": c, "keyword": s["keyword"].strip(), "text": s["text"],
                      "verdict": verdict, "in_group": "yes" if c in together else "no", "kind": kind, "reason": why,
                      "search": search, "all_hidden_passes": "yes" if all_hidden else "no", "coverage": cov,
                      "lost_lines": len(lost) if cov else "", "mutants_found": found, "mutants_lost": missed,
                      "code": "", "theme": "", "note": ""})
    show("  removable together: %s" % (lines_text(together) if together else "none"))
    group = next((name for name in measured if name.startswith("group")), None)
    if group:
        show("  together: coverage " + coverage_text(measured[group][0], measured[group][1], "the group"))
        if mutation and measured[group][0] in ("strong", "weak"):
            show("  together: mutants: without the group the scenario misses %d of the %d it finds"
                 % (mutation[2][group], mutation[1]))
    left = [c for c in alone if c not in together]
    if left:
        show("  note: %s %s redundant alone, but not together with the others"
             % (lines_text(left), "is" if len(left) == 1 else "are"))
    if all_hidden:
        show("  note: the scenario still passes with every Given and When hidden: " +
             ("its Then steps may only check that something did NOT happen, or accept any error (a weak check)"
              if any(s["kind"] == "Outcome" for s in steps) else "it has no Then step"))
    show("  cost: " + cost_text(cost))


# the summary at the end of the report: everything is counted from UNITS and from the rows of the coding sheet
def summary():
    for line in summary_lines([len(UNITS), UNITS.count(False), UNITS.count(True)], SHEET, COV_ROWS, MUT_ROWS,
                              SKIPPED, UNREADABLE, COST):
        show(line)
    name = {"behave": "Behave", "cucumber-js": "Cucumber.js", "cucumber-jvm": "Cucumber-JVM",
            "cucumber-ruby": "Cucumber-Ruby"}[ARGS.framework]
    show("total: %d runs of %s in %.1f s" % (RUNS, name, SECONDS))


# ---- finding everything by itself, so that the user only has to give the project ----

# which framework? @cucumber/cucumber in package.json: Cucumber.js; io.cucumber in pom.xml: Cucumber-JVM;
# the gem cucumber in the Gemfile, its Gemfile.lock (also when another gem such as aruba brings it) or a .gemspec:
# Cucumber-Ruby; else Behave. It also says why, for the report.
# (a Ruby monorepo such as rspec has one Gemfile for all its parts: then BUNDLE_GEMFILE is set from outside)
def find_framework(project):
    package, pom = project / "package.json", project / "pom.xml"
    if package.exists() and "@cucumber/cucumber" in package.read_text(encoding="utf-8", errors="replace"):
        return "cucumber-js", "package.json has @cucumber/cucumber"
    if pom.exists() and "io.cucumber" in pom.read_text(encoding="utf-8", errors="replace"):
        return "cucumber-jvm", "pom.xml has io.cucumber"
    gemfiles = [Path(os.environ["BUNDLE_GEMFILE"])] if os.environ.get("BUNDLE_GEMFILE") else []
    gemfiles += [project / "Gemfile"]
    for gem in [g for f in gemfiles for g in (f, Path(str(f) + ".lock"))] + sorted(project.glob("*.gemspec")):
        if gem.exists() and re.search(r"""['"]cucumber['"]|^\s+cucumber \(""", gem.read_text(encoding="utf-8", errors="replace"), re.M):
            return "cucumber-ruby", "%s has cucumber" % gem.name
    return "behave", "no Cucumber in a package.json, pom.xml or Gemfile"


# the program that runs the tests: node, java, ruby (in PATH or in one of the RUBY_PLACES), or for Behave the
# project's own Python: a virtual environment in the project folder (.venv, venv or env) if there is one,
# otherwise the Python that runs this tool
def find_runner(project):
    if ARGS.framework == "cucumber-ruby":
        return shutil.which("ruby") or next((r for r in (shutil.which("ruby", path=p) for p in RUBY_PLACES) if r), "ruby")
    if ARGS.framework != "behave":
        return "node" if ARGS.framework == "cucumber-js" else "java"
    for venv in (".venv", "venv", "env"):
        for exe in ("Scripts/python.exe", "bin/python"):
            if (project / venv / exe).exists():
                return str(project / venv / exe)
    return sys.executable


# Maven (Cucumber-JVM only): in PATH, in MAVEN_HOME or M2_HOME, or in one of the MAVEN_PLACES
def find_maven():
    places = [os.path.join(os.environ[v], "bin") for v in ("MAVEN_HOME", "M2_HOME") if v in os.environ] + MAVEN_PLACES
    return shutil.which("mvn") or next((m for m in (shutil.which("mvn", path=p) for p in places) if m), None)


# start of the program: read the arguments, copy the project, analyse every scenario, save the report
def main():
    global OUTPUT, ARGS, CUKE_CONFIG, JAVA_ARGS, CUKE_BIN, BASELINE_RUNS, EXACT_MAX
    p = argparse.ArgumentParser(description="Finds Given/When steps that can be removed without changing the result.")
    p.add_argument("project", help="the project folder")
    p.add_argument("features", nargs="?", help="one .feature file or a folder (default: features, for Cucumber-JVM "
                                                "src/test/resources; if that folder does not exist: the whole project)")
    p.add_argument("--timeout", type=int, default=60, help="seconds one test run may take before it is stopped (default 60)")
    p.add_argument("--framework", choices=["behave", "cucumber-js", "cucumber-jvm", "cucumber-ruby"], help="found by itself")
    p.add_argument("--runner", help="the program that runs the tests: the project's Python, node, java or ruby (found by itself)")
    p.add_argument("--maven", help="Cucumber-JVM only: the Maven command (found by itself)")
    p.add_argument("--glue", action="append", help="Cucumber-JVM only: the package with the step code (can be given more than "
                                                   "once; default: every test package that uses io.cucumber.java)")
    p.add_argument("--temp", default=str(TEMP_FOLDER), help="the folder for the copy of the project (default: the folder "
                                                            "temp next to this tool)")
    p.add_argument("--baseline-runs", type=int, default=3, help="how often the unchanged scenario is run (default 3; "
                                                                "a scenario with different results is flaky and left out)")
    p.add_argument("--baseline-only", action="store_true", help="only the baseline runs, nothing is hidden: the "
                                                                 "flakiness check, e.g. --baseline-runs 10 --baseline-only")
    p.add_argument("--exact-max", type=int, default=4, help="up to this many Given/When steps the group search tries every "
                                                            "set, so it finds the largest group (default 4); with more "
                                                            "steps it uses ddmin + pair check (0: always ddmin + pair check)")
    p.add_argument("--coverage", action="store_true", help="Behave and Cucumber-JVM only: for every scenario with a "
                                                           "finding, the product lines that run only because of a "
                                                           "redundant step or the group (weak or strong)")
    p.add_argument("--mutation", action="store_true", help="Cucumber-JVM only: also put small faults into the product lines "
                                                           "the scenario runs: does it still find them without the step? "
                                                           "(with --coverage)")
    p.add_argument("--mutants", type=int, default=6, help="--mutation: how many mutants per scenario (default 6, half of "
                                                          "them on lines that run only because of a step)")
    p.add_argument("--source", action="append", help="--coverage: a folder with product code, relative to the project "
                                                     "(can be given more than once; default: every file except the "
                                                     "feature files, the step code, the tests and installed packages)")
    ARGS = p.parse_args()
    BASELINE_RUNS, EXACT_MAX = ARGS.baseline_runs, ARGS.exact_max
    ARGS.coverage = ARGS.coverage or ARGS.mutation
    bdd_coverage.tool = bdd_mutation.tool = sys.modules[__name__]   # the two parts use this file's options and run()
    sys.stdout.reconfigure(errors="replace")    # scenario names in other scripts (e.g. Chinese) must not crash the output
    project = Path(ARGS.project).resolve()
    ARGS.project_name = project.name
    if not project.is_dir():
        sys.exit("The project folder %s does not exist" % project)

    why = "--framework"
    if not ARGS.framework:
        ARGS.framework, why = find_framework(project)
    js, jvm, rb = ARGS.framework == "cucumber-js", ARGS.framework == "cucumber-jvm", ARGS.framework == "cucumber-ruby"
    # coverage only for Behave and Cucumber-JVM, mutation only for Cucumber-JVM (the choice for the thesis): for the
    # other frameworks the run goes on without them, and the report says so
    dropped = []
    if ARGS.coverage and (js or rb):
        dropped.append("--coverage is only for Behave and Cucumber-JVM, --mutation only for Cucumber-JVM: this run is "
                       "without them")
        ARGS.coverage = ARGS.mutation = False
    if ARGS.mutation and not jvm:
        dropped.append("--mutation is only for Cucumber-JVM: this run measures the coverage only")
        ARGS.mutation = False
    if js and not (project / "node_modules" / "@cucumber" / "cucumber").is_dir():
        sys.exit("Cucumber.js is not installed in the project: run  npm install  in %s" % project)
    runner = ARGS.runner or find_runner(project)
    runner = os.path.abspath(runner) if os.path.exists(runner) else shutil.which(runner)
    if not runner:
        sys.exit("%s was not found: give the program that runs the tests with --runner PATH" % (ARGS.runner or find_runner(project)))
    if ARGS.framework == "behave" and subprocess.run([runner, "-c", "import behave"], capture_output=True).returncode != 0:
        sys.exit("Behave is not installed in %s: give the project's Python with --runner PATH" % runner)
    if jvm:
        ARGS.maven = shutil.which(ARGS.maven) if ARGS.maven else find_maven()
        if not ARGS.maven:
            sys.exit("Maven was not found: give it with --maven PATH, or add its folder to MAVEN_PLACES in bdd-tool.py")
    given = ARGS.features                           # the features that were given (None: the default folder)
    ARGS.features = ARGS.features or ("src/test/resources" if jvm else "features")
    if not (project / ARGS.features).exists():
        if given:                                   # a wrong path must not quietly become the whole project
            sys.exit("%s does not exist in the project folder %s" % (given, project))
        ARGS.features = "."                         # no default folder: every .feature file of the project

    # work on a copy in a temp folder, so the real project is never changed
    # (the tool's own temp folder, not the one of Windows: Storage Sense deletes old files there, and the copied files
    # keep their old dates, so it deleted files of the copy during long runs. A run that is stopped from outside
    # leaves its run_... folder behind; it can be deleted.)
    temp_root = Path(ARGS.temp).resolve()
    temp_root.mkdir(parents=True, exist_ok=True)
    temp = tempfile.mkdtemp(prefix="run_", dir=temp_root)
    copy, behave_json = os.path.join(temp, "project"), os.path.join(temp, "behave")   # reports: behave_1.json, ...
    # Cucumber.js: node_modules (often 100 MB or more) is not copied; a folder link to the original is used instead.
    # Cucumber-JVM: target (the compiled classes) is not copied; Maven compiles the copy again.
    # A Python virtual environment (a folder with a pyvenv.cfg) is never copied; the runner uses the original.
    # Cucumber-Ruby: the installed gems (vendor) and the Bundler settings (.bundle) are not copied; the copy uses the
    # gems of the original. .git IS copied: many .gemspec files list their files with "git ls-files".
    skip = {".git", "__pycache__"} | ({"node_modules"} if js else {"target"} if jvm else {"vendor", ".bundle"} if rb else set())
    if rb:
        skip.discard(".git")
        # the gems: BUNDLE_PATH from outside (a monorepo such as rspec keeps them next to its shared Gemfile), else
        # the project's vendor/bundle if there is one (else Bundler's own place). ruby.exe's folder comes first in
        # PATH, so that "ruby" inside the steps is the same Ruby.
        gems = os.environ.get("BUNDLE_PATH") or (str(project / "vendor" / "bundle") if (project / "vendor" / "bundle").is_dir() else None)
        RUN_ENV.update({"BUNDLE_FROZEN": "true", "PATH": os.path.dirname(runner) + os.pathsep + os.environ["PATH"]},
                       **({"BUNDLE_PATH": gems} if gems else {}))
    if ARGS.framework == "behave":
        # the tool's report writer for Behave (see BEHAVE_FORMATTER), in a folder of its own that is put into PYTHONPATH
        writer = Path(temp, "formatter")
        writer.mkdir()
        (writer / "bddtool_json.py").write_text(BEHAVE_FORMATTER, encoding="utf-8")
        RUN_ENV["PYTHONPATH"] = os.pathsep.join(p for p in (str(writer), os.environ.get("PYTHONPATH")) if p)
    try:
        shutil.copytree(project, copy, ignore=lambda folder, names: [
            n for n in names if n in skip or os.path.isfile(os.path.join(folder, n, "pyvenv.cfg"))])
    except OSError as error:                    # e.g. a path that is longer than Windows allows (260 characters)
        remove_folder(temp)
        sys.exit("The project could not be copied to %s: %s\nIf a path is too long for Windows, give a shorter temp "
                 "folder with --temp (e.g. --temp C:\\tmp)" % (copy, str(error)[:500]))
    # Cucumber.js: a folder link for every node_modules folder of the project. Most projects have one at the top; a
    # pnpm or npm workspace (apps/x, packages/y) has one in every package as well (ridrs.app has 134)
    links = []
    if js:
        for folder, names, _ in os.walk(project):
            names[:] = [n for n in names if n != ".git" and not os.path.isfile(os.path.join(folder, n, "pyvenv.cfg"))]
            if "node_modules" in names:
                names.remove("node_modules")            # never look inside node_modules
                links.append(os.path.join(copy, os.path.relpath(folder, project), "node_modules"))
        for link in links:
            target = os.path.join(str(project), os.path.relpath(link, copy))
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True)
            else:
                os.symlink(target, link, target_is_directory=True)
        CUKE_CONFIG = cucumber_config(copy)
    if rb and subprocess.run([runner, "-S", "bundle", "exec", "cucumber", "--version"], cwd=copy, capture_output=True,
                             env=dict(os.environ, **RUN_ENV)).returncode != 0:
        remove_folder(temp)
        sys.exit("Cucumber-Ruby is not installed for the project: run  bundle install  in %s" % project)
    if rb:      # where the cucumber program of the project's gems is, so that every run can start it directly (see run)
        CUKE_BIN = subprocess.run([runner, "-S", "bundle", "exec", "ruby", "-e", "print Gem.bin_path('cucumber', 'cucumber')"],
                                  cwd=copy, capture_output=True, text=True, env=dict(os.environ, **RUN_ENV)).stdout.strip() or None
    base = Path(copy, ARGS.features)

    #report
    reports = Path(__file__).resolve().parent / "reports"
    reports.mkdir(exist_ok=True)
    name = "%s_%s" % (project.name, base.stem) if base.is_file() else project.name
    report = reports / (name + ".txt")
    OUTPUT = open(report, "w", encoding="utf-8")
    show("Project:   %s" % project)
    show("Framework: %s (%s)" % (ARGS.framework, why))
    show("Runner:    %s" % runner)
    show("Features:  %s" % ARGS.features)
    for note in dropped:
        show("Note:      %s" % note)

    try:
        if jvm:
            started = time.perf_counter()
            JAVA_ARGS = cucumber_jvm_setup(copy, temp)
            show("Maven compiled the copy once in %.1f s (not counted in the cost below)" % (time.perf_counter() - started))
        if ARGS.coverage:
            coverage_setup(copy, temp, runner)
            show("Coverage:  %s" % COVER["tool"])
        if ARGS.mutation:
            show("Mutation:  statement deletion, up to %d mutants per scenario with a finding" % ARGS.mutants)
        # one file, or every .feature file in the folder (not the ones inside node_modules or target)
        files = [base] if base.is_file() else [f for f in sorted(base.rglob("*.feature"))
                                               if not {"node_modules", "target"} & set(f.relative_to(copy).parts)]
        for path in files:
            feature = path.relative_to(copy).as_posix()
            # a file that cannot be read is not tested, and the run goes on with the next file: the Gherkin parser
            # stops at some things that Behave allows (e.g. a step that starts with a small "and"), and a file can
            # have no Feature (e.g. everything is a comment)
            try:
                with open(path, encoding="utf-8", newline="") as fh:
                    text = fh.read()
                parsed = Parser().parse(text).get("feature")
                problem = None if parsed else "it has no Feature"
            except UnicodeDecodeError:
                problem = "it is not UTF-8 text"
            except ParserError as error:
                problem = "the Gherkin parser cannot read it, " + parser_error(error)
            if problem:
                show("\n%s  not tested: %s" % (feature, problem))
                UNREADABLE.append(feature)
                continue
            # the tool writes English keywords (Given, When) into the file when it hides a step, so it tests English files only
            language = parsed["language"]
            if language != "en":
                show("\n%s  not tested: it is written in language '%s'" % (feature, language))
                SKIPPED.append(feature)
                continue
            scs = scenarios(text)
            kinds = {s["line"]: s["kind"] for sc in scs for s in sc["steps"]}    # Context / Action / Outcome of every line
            for sc in scs:
                unit = dict(sc, targets=["%s:%d" % (feature, n) for n in sc["lines"]])   # e.g. features/cart.feature:8
                analyze(copy, runner, feature, text, unit, kinds, behave_json)
            write(copy, feature, text)          # put the file back as it was, before the next file

        summary()
        write_sheet(reports / (name + ".csv"), COLUMNS, SHEET)
        if ARGS.coverage:
            write_sheet(reports / (name + "_coverage.csv"), COV_COLUMNS, COV_ROWS)
        if ARGS.mutation:
            write_sheet(reports / (name + "_mutants.csv"), MUT_COLUMNS, MUT_ROWS)
    finally:
        # delete the copy and close the report; the node_modules links are removed first, so the packages stay untouched
        for link in links:
            try:
                os.readlink(link)                       # still our link? (a project's own tests may have replaced it)
            except OSError:
                continue                                # not a link (or gone): it is deleted with the copy
            os.rmdir(link) if os.name == "nt" else os.unlink(link)
        remove_folder(temp)
        OUTPUT.close()
    print("\nReport saved: %s" % report)
    print("Coding sheet: %s" % (reports / (name + ".csv")))
    if ARGS.coverage:
        print("Coverage:     %s" % (reports / (name + "_coverage.csv")))
    if ARGS.mutation:
        print("Mutants:      %s" % (reports / (name + "_mutants.csv")))


if __name__ == "__main__":
    main()
