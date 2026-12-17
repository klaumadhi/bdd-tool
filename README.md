# bdd-tool: finding removable steps in BDD scenarios

Thesis "Quality of Scenarios in BDD" (2027).

`bdd-tool.py` finds **Given and When steps that can be removed** from a Gherkin scenario without changing its result.
It hides one step at a time (the step becomes a comment, so all line numbers stay the same), runs the scenario
with the project's own test runner, and compares the result with the unchanged scenario. Then a group search looks
for steps that can be removed **together**: with up to 4 Given/When steps it tries every set, the largest first, so
it finds the largest group; with more steps it uses ddmin (Zeller and Hildebrandt 2002) plus a pair check.
Then steps are checks, so they are never removed. Every scenario is tested alone. Before anything is hidden, it runs
3 times unchanged and must pass every time; otherwise it is left out (flaky, or it does not pass alone).

With `--coverage` and `--mutation` the tool also measures what a redundant step adds to the test: which lines of the
product code run only because of the step (weak redundancy: some lines, strong redundancy: none), and whether the
scenario still finds small faults in the product code (statement deletion mutants) without the step.

Supported frameworks (found automatically):

| Framework | Language | How a check is run | `--coverage` / `--mutation` |
|---|---|---|---|
| Behave | Python | `python -m behave` | coverage (coverage.py) |
| Cucumber.js | JavaScript / TypeScript | `node node_modules/@cucumber/cucumber/bin/cucumber.js` | no |
| Cucumber-JVM | Java (Maven) | `java ... io.cucumber.core.cli.Main` (Maven compiles the copy once at the start) | coverage (JaCoCo) and mutation |
| Cucumber-Ruby | Ruby | `ruby -rbundler/setup <cucumber>` (the project's gems) | no |

For a framework without coverage or mutation the run goes on without them, and the report says so in a "Note:" line.

The real project is never changed: the tool works on a copy in its `temp` folder. Every check starts a new
process, so one check cannot change the result of the next one. Scenarios inside `Rule:` blocks are analysed too.

## Files

| File | What is in it |
|---|---|
| `bdd-tool.py` | the main part and the file you start: the copy of the project, reading the feature files with the Gherkin parser, hiding steps, running the scenarios, the group search, the report and the coding sheet |
| `bdd_coverage.py` | `--coverage`: line coverage of the product code, with coverage.py (Behave) or the JaCoCo agent (Cucumber-JVM) |
| `bdd_mutation.py` | `--mutation`: statement deletion mutants for Java, each one compiled with `javac` |
| `bdd-tool.cmd` | starts `bdd-tool.py` on Windows with a fixed Python |
| `check_demo_shop.py` | compares the coding sheet of a demo shop with its planted answers |
| `Projects/` | the 4 demo shops |
| `results/` | the reports of the tool on the demo shops and the real projects, with tables of the numbers (`results/README.md`) |

The three `.py` files of the tool must stay in the same folder; `bdd-tool.py` imports the other two.

`COMMANDS.md` is my own list of commands for the projects I tested, and `READY_PROJECTS.md` the list of the 109
projects that are ready for the tool; their paths are the ones on my laptop.

## Requirements

- Python 3.10 or newer with the packages in `requirements.txt` (the Gherkin parser and Behave)
- for the project under test: its own runtime (Python, Node, Java + Maven, or Ruby + Bundler), with its
  dependencies installed (`pip install`, `npm install`, `mvn test-compile`, `bundle install`)
- `--coverage` with Behave: coverage.py installed in the project's own Python (`pip install coverage`)
- `--coverage` with Cucumber-JVM: the JaCoCo agent (`org.jacoco.agent`, runtime jar), `org.jacoco.core` and ASM in
  the local Maven folder. The tool looks in `-Dmaven.repo.local=...` of `MAVEN_OPTS`, in `~/.m2/settings.xml`, in
  `~/.m2/repository` and in the folders of `M2_PLACES` at the top of `bdd_coverage.py`; nothing is downloaded. `--mutation` also needs `javac` (a JDK), because every mutant is compiled.

## Usage

```powershell
python bdd-tool.py PROJECT [FEATURES]        # FEATURES: one .feature file or a folder (default: features)
python bdd-tool.py PROJECT --mutation        # also coverage and mutation testing (includes --coverage)
```

On Windows, `bdd-tool.cmd` starts the script with a fixed Python (change the path in it).

Options:

| Option | Meaning |
|---|---|
| `--framework NAME` | behave, cucumber-js, cucumber-jvm or cucumber-ruby (found by itself) |
| `--runner PATH` | the program that runs the tests: the project's Python, node, java or ruby (found by itself) |
| `--maven CMD` | Cucumber-JVM only: the Maven command (found by itself) |
| `--glue PACKAGE` | Cucumber-JVM only: the package with the step code, can be given more than once (default: every test package that uses `io.cucumber.java`) |
| `--timeout S` | seconds one run may take (default 60) |
| `--temp FOLDER` | where the copy of the project is made (default: the folder `temp` next to the tool) |
| `--baseline-runs N` | how often the unchanged scenario runs first (default 3); different results mean it is flaky |
| `--baseline-only` | the flakiness check: only the baseline runs, e.g. `--baseline-runs 10 --baseline-only` |
| `--exact-max N` | up to this many Given/When steps the group search tries every set (default 4; 0: always ddmin + pair check) |
| `--coverage` | Behave and Cucumber-JVM only: the product lines that run only because of a redundant step or the group (weak or strong) |
| `--mutation` | Cucumber-JVM only: small faults in the product lines the scenario runs; does it still find them without the step? (includes `--coverage`; for Behave it gives the coverage only) |
| `--mutants N` | `--mutation`: mutants per scenario (default 6, half of them on lines that run only because of a step) |
| `--source FOLDER` | `--coverage`: a folder with product code (default: every file except the feature files, the step code, the tests and installed packages) |

Output: `reports/<name>.txt` (one line per step with the reason, groups, the cost per phase) and
`reports/<name>.csv` (a coding sheet with one row per step; the column `all_hidden_passes` marks scenarios that
still pass with every Given and When hidden, so their Then steps check very little). With `--coverage` also
`reports/<name>_coverage.csv`, with `--mutation` also `reports/<name>_mutants.csv`.

## Demo shops

`Projects/demo_shop*` are four small shops with the same feature files in four frameworks. They contain
planted cases (steps that are redundant, needed, only redundant together, weak checks, ...) with known answers:

```powershell
python bdd-tool.py Projects/demo_shop
python check_demo_shop.py reports/demo_shop.csv      # expected: 98 right, 0 wrong, 3 known limit, 1 missing
```

The missing row is planted on purpose: `cache.feature:8` fails when it runs alone, so the baseline leaves it out.
The four shops give the same verdicts, also with `--mutation`.

Before the other shops can run: `npm install` in `demo_shop_js`, `bundle install` in `demo_shop_ruby`
(the gems go to `vendor/bundle`), and Maven must be able to get the packages of `demo_shop_java/pom.xml`
(a local Maven folder can be set in `demo_shop_java/.mvn/maven.config` with `-Dmaven.repo.local=...`).

## Limits

- Only English feature files.
- Cucumber-JVM: Maven only (no Gradle), Cucumber 5 or newer; step code outside `src/test` needs `--glue`.
- Coverage only sees product code that runs in the same process as the steps (not in a server, another program or
  a browser); the report calls such scenarios "not measurable".
- Every check starts a new process, so a project with many scenarios can take hours or days.

## Use of AI

Parts of the code, the demo shops and this README were written with the help of an AI assistant on my request;
the tool is tested on the demo shops with `check_demo_shop.py`. 