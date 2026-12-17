# bdd_coverage.py: the coverage part of bdd-tool.py (--coverage). bdd-tool.py imports it and calls coverage_setup(),
# covered_lines() (in run), coverage_of() and coverage_text(). bdd_mutation.py uses COVER and line_order().
#
# ---- coverage and mutation (--coverage, --mutation): is a redundant step weakly or strongly redundant? ----
# Coverage is only for Behave (Python) and Cucumber-JVM (Java), mutation only for Cucumber-JVM (the choice for the
# thesis; main says so in the report for the other frameworks). Each language's own coverage tool; nothing is
# downloaded: coverage.py (Behave; it must be installed in the project's Python) and the JaCoCo agent from the local
# Maven folder (Cucumber-JVM). Only the product code counts (see product_file). The product must run in the same
# process as the steps: code that runs in a server, another program or a browser is not seen ("not measurable").

import functools
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# the main part of the tool (bdd-tool.py); its main() puts it here before the first run. This part uses its options
# (tool.ARGS), the settings of every test run (tool.RUN_ENV), the Java options (tool.JAVA_ARGS) and its run(),
# write() and variant().
tool = None

M2_PLACES = [r"C:\gh\tools\m2repo"]         # the local Maven folder on this computer if it is not ~/.m2/repository
                                            # (--coverage for Cucumber-JVM takes JaCoCo from there)
COVER = {}              # --coverage: what the measuring needs (see coverage_setup)
COV_ROWS = []           # --coverage: one row per hidden step or group (reports/<name>_coverage.csv)
COV_COLUMNS = ["project", "feature", "scenario_line", "hidden", "coverage", "covered_lines", "lost_lines", "lost"]


# folders that hold no product code: feature files, step code, Cucumber's support code, tests, installed packages
NOT_PRODUCT = {"features", "steps", "step_definitions", "support", "test", "tests", "spec", "node_modules", "vendor",
               ".bundle", "target", "site-packages"}
# Behave: a file that defines steps or hooks is step code, also when it is in another folder (@given(...) or a hook
# function of environment.py)
FRAMEWORK_CODE = r"^\s*@(given|when|then|step|Given|When|Then|Step)\s*\(|^def (before|after)_(all|feature|scenario|step|tag)\s*\("

# Cucumber-JVM: reads the file of the JaCoCo agent and prints every line that ran, with the package folder of its class
# ("shop/Cart.java:12"). It uses only the JaCoCo library from the local Maven folder; the tool compiles it once.
JACOCO_LINES = '''import java.io.File;
import java.io.PrintWriter;
import org.jacoco.core.analysis.Analyzer;
import org.jacoco.core.analysis.CoverageBuilder;
import org.jacoco.core.analysis.IClassCoverage;
import org.jacoco.core.analysis.ICounter;
import org.jacoco.core.tools.ExecFileLoader;

public class JacocoLines {
    public static void main(String[] args) throws Exception {
        ExecFileLoader loader = new ExecFileLoader();
        loader.load(new File(args[0]));
        CoverageBuilder builder = new CoverageBuilder();
        new Analyzer(loader.getExecutionDataStore(), builder).analyzeAll(new File(args[1]));
        try (PrintWriter out = new PrintWriter(args[2], "UTF-8")) {
            for (IClassCoverage c : builder.getClasses()) {
                for (int i = c.getFirstLine(); i >= 0 && i <= c.getLastLine(); i++) {
                    int s = c.getLine(i).getStatus();
                    if (s == ICounter.FULLY_COVERED || s == ICounter.PARTLY_COVERED) {
                        out.println(c.getPackageName() + "/" + c.getSourceFileName() + ":" + i);
                    }
                }
            }
        }
    }
}
'''


# Cucumber-JVM, --coverage: the JaCoCo agent and library, and ASM (which JaCoCo needs), from the local Maven folder:
# the newest version that is there. Gives (the agent jar, [the library jars]) or (None, None).
def find_jacoco():
    places = re.findall(r"-Dmaven\.repo\.local=(\S+)", os.environ.get("MAVEN_OPTS", ""))
    settings = Path.home() / ".m2" / "settings.xml"
    if settings.exists():
        places += re.findall(r"<localRepository>\s*(.*?)\s*</localRepository>",
                             settings.read_text(encoding="utf-8", errors="replace"))
    places += [str(Path.home() / ".m2" / "repository")] + M2_PLACES

    def newest(versions):                           # "0.8.16" comes after "0.8.2"
        return sorted(versions, key=lambda v: [int(x) if x.isdigit() else -1 for x in re.split(r"[.-]", v)])[-1]

    for m2 in map(Path, places):
        jacoco, asm = m2 / "org" / "jacoco", m2 / "org" / "ow2" / "asm"
        agent = lambda v: jacoco / "org.jacoco.agent" / v / ("org.jacoco.agent-%s-runtime.jar" % v)
        core = lambda v: jacoco / "org.jacoco.core" / v / ("org.jacoco.core-%s.jar" % v)
        asm_jars = lambda v: [asm / a / v / ("%s-%s.jar" % (a, v)) for a in ("asm", "asm-commons", "asm-tree")]
        found = [v.name for v in (jacoco / "org.jacoco.agent").glob("*") if agent(v.name).exists() and core(v.name).exists()]
        asms = [v.name for v in (asm / "asm").glob("*") if all(j.exists() for j in asm_jars(v.name))]
        if found and asms:
            v = newest(found)
            return str(agent(v)), [str(core(v))] + [str(j) for j in asm_jars(newest(asms))]
    return None, None


# --coverage: gets everything ready once, before the first run (it stops with a message if a tool is missing)
def coverage_setup(copy, temp, runner):
    folder = Path(temp, "coverage")
    folder.mkdir()
    if tool.ARGS.framework == "behave":
        version = subprocess.run([runner, "-c", "import coverage; print(coverage.__version__)"], capture_output=True, text=True)
        if version.returncode != 0:
            sys.exit("coverage.py is not installed in %s: install it there (%s -m pip install coverage), or leave out "
                     "--coverage and --mutation" % (runner, runner))
        COVER["tool"] = "coverage.py %s" % version.stdout.strip()
        COVER["rcfile"] = str(folder / "empty.coveragerc")
        Path(COVER["rcfile"]).write_text("# empty: the project's own coverage settings are not used\n", encoding="utf-8")
        # a project in a src folder that is installed "editable" would be loaded from the real project folder: the src
        # folder of the copy comes first, so that the copy is measured
        if Path(copy, "src").is_dir():
            tool.RUN_ENV["PYTHONPATH"] = os.pathsep.join([str(Path(copy, "src")), tool.RUN_ENV["PYTHONPATH"]])
    else:                                           # Cucumber-JVM
        agent, jars = find_jacoco()
        if not agent:
            sys.exit("JaCoCo was not found in the local Maven folder: build any project once with the jacoco-maven-plugin, "
                     "or add the folder to M2_PLACES in bdd_coverage.py")
        javac = shutil.which("javac") or shutil.which("javac", path=os.path.dirname(runner))
        if not javac:
            sys.exit("javac (the Java compiler of a JDK) was not found; --coverage needs it for Cucumber-JVM")
        (folder / "JacocoLines.java").write_text(JACOCO_LINES, encoding="utf-8")
        done = subprocess.run([javac, "-nowarn", "-cp", os.pathsep.join(jars), "-d", str(folder),
                               str(folder / "JacocoLines.java")], capture_output=True, text=True, errors="replace")
        if done.returncode != 0:
            sys.exit("JacocoLines.java did not compile:\n" + (done.stdout + done.stderr)[-1000:])
        classes = Path(copy, "target", "classes")
        # the agent watches only the product's packages (the classes Maven compiled into target/classes)
        packages, roots = sorted({c.parent.relative_to(classes).as_posix().replace("/", ".")
                                  for c in classes.rglob("*.class")}), []
        for package in packages:
            if package != "." and not any(package.startswith(r + ".") for r in roots):
                roots.append(package)
        alone = sorted({c.stem.split("$")[0] + "*" for c in classes.glob("*.class")})    # classes without a package
        argfile = Path(tool.JAVA_ARGS[0][1:]).read_text(encoding="utf-8")
        COVER.update(agent=agent, javac=javac, jacoco_cp=os.pathsep.join(jars + [str(folder)]), classes=str(classes),
                     includes=":".join([r + ".*" for r in roots] + alone) or "none",
                     classpath=re.search(r'-cp "([^"]*)"', argfile).group(1),
                     java_files=sorted(p.relative_to(copy).as_posix() for p in Path(copy).rglob("*.java")
                                       if "target" not in p.relative_to(copy).parts),
                     tool="JaCoCo %s agent" % Path(agent).parent.name)


# --coverage: the path of a file relative to the copy ("shop/cart.py"), or None if it is not in the copy
def inside_copy(copy, path):
    path = path if os.path.isabs(path) else os.path.join(copy, path)
    try:
        rel = os.path.relpath(path, copy)
    except ValueError:                              # on another drive
        return None
    return None if rel.startswith("..") else rel.replace("\\", "/")


# --coverage: is this file (a path relative to the copy) product code? With --source: only the files in those folders.
# Otherwise every file except the feature files and the step code: not in one of the NOT_PRODUCT folders or the
# features folder, and not a file that uses the BDD framework itself (FRAMEWORK_CODE). Cucumber-JVM: JaCoCo only
# reads target/classes, the classes of the product.
@functools.cache
def product_file(copy, rel):
    low = rel.lower()
    if tool.ARGS.source:
        return any(low.startswith(s.replace("\\", "/").strip("/").lower() + "/") for s in tool.ARGS.source)
    if tool.ARGS.framework == "cucumber-jvm":
        return True
    features = Path(tool.ARGS.features).as_posix().strip("/").lower()
    if set(low.split("/")[:-1]) & NOT_PRODUCT or (features not in ("", ".") and low.startswith(features + "/")):
        return False
    code = Path(copy, rel).read_text(encoding="utf-8", errors="replace")
    return not re.search(FRAMEWORK_CODE, code, re.M)


# --coverage, Cucumber-JVM: the source file of a class file name from JaCoCo ("shop/Cart.java" -> "src/main/java/shop/Cart.java")
@functools.cache
def java_source(name):
    return next((p for p in COVER["java_files"] if p == name or p.endswith("/" + name)), None)


# --coverage: the product lines that one run covered (see run), as "path:line" with the path relative to the copy.
# The files with the coverage data are deleted afterwards.
def covered_lines(copy, runner, out):
    ran = []                                        # (file, line number) of every line that ran
    if tool.ARGS.framework == "behave":
        subprocess.run([runner, "-m", "coverage", "json", "--rcfile", COVER["rcfile"], "--data-file", out + ".coverage",
                        "-o", out + ".cov.json", "-q"], cwd=copy, capture_output=True,
                       env=dict(os.environ, PYTHONUTF8="1", **tool.RUN_ENV))
        if os.path.exists(out + ".cov.json"):
            files = json.loads(Path(out + ".cov.json").read_text(encoding="utf-8"))["files"]
            ran = [(f, n) for f, data in files.items() for n in data["executed_lines"]]
    else:                                           # Cucumber-JVM
        if os.path.exists(out + ".exec"):
            subprocess.run([runner, "-cp", COVER["jacoco_cp"], "JacocoLines", out + ".exec", COVER["classes"], out + ".lines"],
                           capture_output=True)
        if os.path.exists(out + ".lines"):
            for item in Path(out + ".lines").read_text(encoding="utf-8").split():
                name, n = item.rsplit(":", 1)
                source = java_source(name.lstrip("/"))
                if source:
                    ran.append((source, int(n)))
    for leftover in (".coverage", ".cov.json", ".exec", ".lines"):
        Path(out + leftover).unlink(missing_ok=True)
    found = set()
    for path, n in ran:
        rel = inside_copy(copy, path)
        if rel and product_file(copy, rel):
            found.add("%s:%d" % (rel, n))
    return found


# "shop/cart.py:12" sorts by the file, then by the line number
def line_order(label):
    path, n = label.rsplit(":", 1)
    return path, int(n)


# "shop/cart.py:12, 13, shop/store.py:4" (at most 10 lines, then "and 5 more")
def lines_of(labels, most=10):
    parts, last = [], None
    for label in labels[:most]:
        path, n = label.rsplit(":", 1)
        parts.append(n if path == last else label)
        last = path
    return ", ".join(parts) + (" and %d more" % (len(labels) - most) if len(labels) > most else "")


# what the coverage of a hidden step or group means, for the report
def coverage_text(verdict, lost, what):
    if verdict == "strong":
        return "strong, no product line runs only because of %s" % what
    if verdict == "weak":
        return "weak, %d product line%s only because of %s: %s" % (len(lost), "s run" if len(lost) > 1 else " runs",
                                                                     what, lines_of(lost))
    if verdict == "not measurable":
        return ("not measurable, no product line of the copy runs (the product runs in another process, or it is "
                "loaded from outside the copy; --source names the product folders)")
    return "not measured, the scenario gives another result with coverage on"


# --coverage: the scenario runs with line coverage, unchanged and with each variant hidden (a redundant step, or the
# group). Product lines that run unchanged but no longer with the variant hidden are "lost": the variant is weakly
# redundant (it runs product code, but no check notices when that code does not run). No lost lines: strongly
# redundant. Gives the lines of the unchanged run and {variant: (verdict, lost lines)}; the verdict is "strong",
# "weak", "not measurable" (no product line ran) or "not measured" (another result with coverage on).
def coverage_of(copy, runner, feature, text, unit, baseline, variants, report):
    def measure(hidden):
        tool.write(copy, feature, tool.variant(text, unit["steps"], frozenset(hidden)))
        return tool.run(copy, runner, unit["targets"], report, cover=True)

    full, found = measure(()), {}
    for name, hidden in variants:
        if full.statuses != baseline:
            found[name] = ("not measured", [])
        elif not full.lines:
            found[name] = ("not measurable", [])
        else:
            without = measure(hidden)
            lost = sorted(full.lines - (without.lines or set()), key=line_order)
            found[name] = ("weak" if lost else "strong", lost) if without.statuses == baseline else ("not measured", [])
    tool.write(copy, feature, text)
    return (full.lines or set()) if full.statuses == baseline else set(), found
