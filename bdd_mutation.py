# bdd_mutation.py: the mutation part of bdd-tool.py (--mutation, Cucumber-JVM only). bdd-tool.py imports it and
# calls mutants_of(). It uses the coverage part: the lines a scenario runs, COVER (javac, the classes) and line_order().

import os
import random
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

from bdd_coverage import COVER, line_order

# the main part of the tool (bdd-tool.py); its main() puts it here before the first run. This part uses its options
# (tool.ARGS), the settings of every test run (tool.RUN_ENV), its cost counter (tool.SECONDS) and its run(), write()
# and variant().
tool = None

MUT_ROWS = []           # --mutation: one row per mutant and hidden step or group (reports/<name>_mutants.csv)
MUT_COLUMNS = ["project", "feature", "scenario_line", "mutated", "on_lost_line", "original_code", "mutant_code",
               "found_unchanged", "hidden", "found_hidden", "detection_lost"]


# --mutation (Cucumber-JVM only): statement deletion [DOL13], one mutant per line: the first change in this list that
# still compiles. A statement becomes an empty one (";"); an if, while or for gets the condition false (its block is
# skipped); a field without its value, or null; a return of false, 0, null or "". Lines that are not statements
# (class and method headers, else, closing braces, comments, imports) are not changed.
NOT_STATEMENT = (r"(\}|package |import |@|((public|private|protected|abstract|final|static)\s+)*"
                 r"(class|interface|enum|record)\s|try\b|catch\b|else\b|//|/\*|\*)")
METHOD_HEADER = r"[\w<>\[\],.? ]+\([^;]*\)\s*(throws\s+[\w., ]+)?\s*\{$"


def mutant_lines(line):
    indent, s = line[:len(line) - len(line.lstrip())], line.strip()
    if not s or re.match(NOT_STATEMENT, s):
        return []
    if re.match(METHOD_HEADER, s) and not re.match(r"(if|for|while|switch|catch)\b", s):
        return []
    if re.match(r"(if|while|for)\s*\(.*\)\s*\{\s*$", s):
        return [indent + "if (false) {"]
    out = [indent + ";"]
    m = re.match(r"(.*?\S)\s*=\s*[^=].*;\s*$", s)           # a field with a value: without the value, or null
    if m:
        out += [indent + m.group(1) + ";", indent + m.group(1) + " = null;"]
    if s.startswith("return "):
        out += [indent + "return %s;" % v for v in ("false", "0", "null", '""')]
    return out


# --mutation: does the changed file still compile? javac puts the new classes into target/classes
def compiles(path):
    cmd = [COVER["javac"], "-nowarn", "-proc:none", "-implicit:none", "-encoding", "UTF-8", "-cp", COVER["classpath"],
           "-d", COVER["classes"], path]
    return subprocess.run(cmd, capture_output=True, env=dict(os.environ, **tool.RUN_ENV)).returncode == 0


# --mutation: puts the mutant of one line ("path:line") into the copy. Gives (file, its original text, the original
# line, the mutant line, the saved classes), or None if no mutant of the line compiles. The classes of the package are
# saved first, so that undo_mutant can put them back exactly.
def apply_mutant(copy, label):
    started = time.perf_counter()
    name, n = label.rsplit(":", 1)
    n = int(n)
    try:
        with open(os.path.join(copy, name), encoding="utf-8", newline="") as fh:
            original = fh.read()
    except (OSError, UnicodeDecodeError):
        return None
    lines = original.split("\n")
    old = lines[n - 1] if n <= len(lines) else ""
    package = re.search(r"^\s*package\s+([\w.]+)\s*;", original, re.M)
    folder = Path(COVER["classes"], *(package.group(1).split(".") if package else []))
    saved = (folder, {c.name: c.read_bytes() for c in folder.glob("*.class")})
    found = None
    for new in mutant_lines(old.rstrip("\r")):
        if new.strip() == old.strip():
            continue
        lines[n - 1] = new + ("\r" if old.endswith("\r") else "")
        tool.write(copy, name, "\n".join(lines))
        if compiles(os.path.join(copy, name)):
            found = (name, original, old.strip(), new.strip(), saved)
            break
    if not found:
        undo_mutant(copy, (name, original, None, None, saved))
    tool.SECONDS += time.perf_counter() - started        # the compiling is part of the cost of --mutation
    return found


# --mutation: puts the original file (and, for Java, the original classes) back
def undo_mutant(copy, mutant):
    name, original, _, _, saved = mutant
    tool.write(copy, name, original)
    if saved:
        folder, classes = saved
        for c in folder.glob("*.class"):
            if c.name not in classes:
                c.unlink()
        for c, data in classes.items():
            Path(folder, c).write_bytes(data)


# --mutation: statement deletion on a sample of the product lines that the unchanged scenario runs: up to half of
# --mutants from the lost lines, the rest from the other lines it runs (a fault there can also need the step's data
# to show). The sample is random, but the same in every run. Every mutant runs with the unchanged scenario; one that
# the scenario finds (another result) runs again with each variant hidden. Found with the step but not without it:
# removing the step loses bug detection. A lost line does not run without the step, so there its mutant cannot be
# found (no run needed). A mutant that the unchanged scenario does not find is not run again.
# Gives (mutants made, mutants found by the unchanged scenario, {variant: finds lost without it}).
def mutants_of(copy, runner, feature, text, unit, baseline, variants, measured, covered, report):
    variants = [(name, hidden) for name, hidden in variants if measured[name][0] in ("strong", "weak")]
    rnd = random.Random("%s:%d" % (feature, unit["line"]))
    lost = sorted({label for _, labels in measured.values() for label in labels}, key=line_order)
    rest = sorted(covered - set(lost), key=line_order)
    rnd.shuffle(lost)
    rnd.shuffle(rest)
    tried, made, finds, losses = set(), 0, 0, Counter()
    for pool, limit in ((lost, (tool.ARGS.mutants + 1) // 2), (rest, tool.ARGS.mutants), (lost, tool.ARGS.mutants)):
        for label in pool:
            if made >= limit or not variants:
                break
            if label in tried:
                continue
            tried.add(label)
            mutant = apply_mutant(copy, label)
            if not mutant:
                continue
            try:
                made += 1
                found = tool.run(copy, runner, unit["targets"], report).statuses != baseline
                finds += found
                for name, hidden in variants:
                    on_lost = label in measured[name][1]
                    if not found:
                        hidden_found = ""
                    elif on_lost:
                        hidden_found = "no (the line does not run)"
                    else:
                        tool.write(copy, feature, tool.variant(text, unit["steps"], frozenset(hidden)))
                        hidden_found = "yes" if tool.run(copy, runner, unit["targets"], report).statuses != baseline else "no"
                        tool.write(copy, feature, text)
                    losses[name] += hidden_found.startswith("no")
                    MUT_ROWS.append({"project": tool.ARGS.project_name, "feature": feature, "scenario_line": unit["line"],
                                     "mutated": label, "on_lost_line": "yes" if on_lost else "no",
                                     "original_code": mutant[2], "mutant_code": mutant[3],
                                     "found_unchanged": "yes" if found else "no", "hidden": name,
                                     "found_hidden": hidden_found, "detection_lost": "yes" if hidden_found.startswith("no") else "no"})
            finally:
                undo_mutant(copy, mutant)
    return made, finds, losses
