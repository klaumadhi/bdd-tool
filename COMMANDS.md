# Commands for every project

## How to use it

1. Open PowerShell and go to the tool folder:

```powershell
cd C:\Users\PC\Desktop\bdd-tool-current
```

2. If the project has "Settings first", paste those lines first, in the same window. Use a new window for the next
   project, or paste the "Afterwards" lines, so that one project's settings do not reach the next one.
3. Paste the command. The report is printed and saved as `reports\<name>.txt` and `reports\<name>.csv`; a report
   with the same name is overwritten. Ctrl+C stops a run; then delete what is left in the folder `temp`.

Times: from earlier runs, partly with four projects at once, so one project alone can be faster. JVM projects need up
to a few minutes more at the start, because Maven compiles the copy. Times "with 3 parts" are from an earlier version
which split a project into 3 parts that ran at the same time (`bdd-tool-parallel`, now removed). The tool now
runs as one process, so one project takes about twice as long as those times; the results are the same.

All options (`.\bdd-tool --help` prints them too):

| Option | What it does |
|---|---|
| `PROJECT` | the project folder |
| `FEATURES` | one .feature file or a folder (default: `features`, for Cucumber-JVM `src\test\resources`; if that folder does not exist: the whole project) |
| `--runner PATH` | the program that runs the tests: the project's Python, node, java or ruby. Found by itself; for Behave a `.venv`, `venv` or `env` folder in the project is used if there is one |
| `--framework NAME` | `behave`, `cucumber-js`, `cucumber-jvm` or `cucumber-ruby`. Found by itself |
| `--glue PACKAGE` | Cucumber-JVM only: the package with the step code (can be given more than once; default: every test package that uses io.cucumber.java) |
| `--maven COMMAND` | Cucumber-JVM only: the Maven command, if the tool does not find it by itself |
| `--temp FOLDER` | the folder for the copy of the project (default: the folder `temp` next to the tool) |
| `--timeout SECONDS` | how long one test run may take before it is stopped (default 60) |
| `--baseline-runs N` | how often the unchanged scenario runs first (default 3; different results = flaky, left out) |
| `--baseline-only` | only the baseline runs, nothing is hidden (the flakiness check) |
| `--exact-max N` | up to N Given/When steps the group search tries every set (default 4; 0 = always ddmin + pair check) |
| `--coverage` | Behave and Cucumber-JVM only: line coverage of the product code for every scenario with a finding (weak or strong) |
| `--mutation` | Cucumber-JVM only: small faults in the product code: does the scenario still find them without the step? (includes `--coverage`; for Behave it gives the coverage only) |
| `--mutants N` | with `--mutation`: mutants per scenario (default 6) |
| `--source FOLDER` | with `--coverage`: a folder with product code, relative to the project (can be given more than once) |

## Short runs

The demo shop, one small file (9 runs, about 9 s):

```powershell
.\bdd-tool Projects\demo_shop features\cache.feature
```

One small real project per framework:

```powershell
.\bdd-tool Projects_for_later\quizzer features\Study\StudentInitiatesQuiz.feature --runner C:\gh\venv_app_quizzer\Scripts\python.exe
```

```powershell
.\bdd-tool Projects_for_later\veggies tests\functional\features\state\state.feature
```

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
.\bdd-tool C:\gh\jvm\02161-Software-Engineering-Project features\project-features\assign_project_leader.feature
```

```powershell
.\bdd-tool C:\gh\rb\cuke_modeler testing\cucumber\features\analysis\step_comparison.feature
```

## Demo shops

```powershell
.\bdd-tool Projects\demo_shop
& C:\gh\venv_ir\Scripts\python.exe check_demo_shop.py
```

```powershell
.\bdd-tool Projects\demo_shop_js
& C:\gh\venv_ir\Scripts\python.exe check_demo_shop.py reports\demo_shop_js.csv
```

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
.\bdd-tool Projects\demo_shop_java
& C:\gh\venv_ir\Scripts\python.exe check_demo_shop.py reports\demo_shop_java.csv
```

```powershell
.\bdd-tool Projects\demo_shop_ruby
& C:\gh\venv_ir\Scripts\python.exe check_demo_shop.py reports\demo_shop_ruby.csv
```

Whole shop: Behave about 4 min (302 runs); Cucumber.js about 10 min (302 runs); Cucumber-JVM about 9 min (302 runs); Cucumber-Ruby about 23 min (302 runs).
(These times are from the first tool; since then the tool starts Java and Ruby faster. It runs the baseline 3 times,
as before; `--baseline-runs 1` runs it once.)

## Speed changes

Measured (whole shop, wall time; the results were the same as before in every run):

| Shop | before | now |
|---|---|---|
| Behave | 146 s | 127 s |
| Cucumber.js | 435 s | 280 s |
| Cucumber-JVM | 424 s | 310 s |
| Cucumber-Ruby | 1254 s | 968 s |

Every run checks each scenario 3 times unchanged first (the baseline); a scenario with different results is flaky and
left out. A stricter flakiness check, once per project: only the baseline, 10 times, nothing hidden.

```powershell
.\bdd-tool Projects\demo_shop --baseline-runs 10 --baseline-only
```

Cucumber-JVM with a fixed package for the step code (can be given more than once):

```powershell
.\bdd-tool Projects\demo_shop_java --glue shop.steps
```

Scenarios inside `Rule:` blocks are now analysed too.

## Group search, coverage and mutation

**Group search.** For a scenario with up to 4 Given/When steps, the tool tries every set of steps, the largest first,
so "removable together" is the largest group. With more steps it uses ddmin + pair check, as before. The column
`search` of the coding sheet says which search a scenario got. `--exact-max N` changes the limit of 4
(`--exact-max 0`: always ddmin + pair check).

**Weak check.** The column `all_hidden_passes` is `yes` when the scenario still passes with every Given and When
hidden. Then its Then steps only check that something did NOT happen, or accept any error, or there is no Then step.
The report adds a note. This needs no extra run.

**Coverage** (`--coverage`). Every scenario with a finding runs with line coverage: unchanged, without each redundant
step, and without the group. If product lines run only because of the step, it is "weak"; if no line is lost, it is
"strong". "not measurable" means no product line of the copy ran: the product runs in a server, another program or a
browser, or it is loaded from outside the copy. Each language's own tool is used, and nothing is downloaded:
coverage.py (it must be installed in the project's Python) and JaCoCo from the local Maven folder (it needs `javac`).
Coverage is only for Behave and Cucumber-JVM, mutation only for Cucumber-JVM (my decision: coverage for Java
and Python, mutation for Java). For Cucumber.js and Cucumber-Ruby the tool runs without them and says so in a "Note:"
line of the report. (Before the cut the tool also measured Cucumber.js with Node's V8 coverage and Cucumber-Ruby with
Ruby's Coverage module, and made mutants for all four languages; that version is in
`Desktop\thesis-tool - BDD\later\bdd-tool_16_Dec_before_cut_coverage_mutation.py`, and the runs before the cut used
it.) Product code is every file
except the feature files, the step and support code, the tests and the installed packages; `--source FOLDER` names
the product folders instead (it can be given more than once). The extra sheet is `reports\<name>_coverage.csv`.

```powershell
.\bdd-tool Projects\demo_shop --coverage
```

**Mutation** (`--mutation`, which includes `--coverage`; Cucumber-JVM only). The tool puts small faults into the Java
product code of the copy (statement deletion: a statement is removed, or an if gets the condition false), in up to 6 lines per scenario
with a finding (`--mutants N`). Half of them are on lines that run only because of a step, the others on the other
lines the scenario runs. Every mutant runs with the unchanged scenario. If the scenario finds it (another result), it
runs again without each redundant step and without the group. "misses" in the report means: found with the step, not
without it, so removing the step loses bug detection. The extra sheet is `reports\<name>_mutants.csv`. The real
project is never changed.

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
.\bdd-tool Projects\demo_shop_java --mutation
```

Whole demo shop with `--mutation` (wall time; tool before the cut), measured with 3 parts: Behave 211 s (128 s without),
Cucumber.js 464 s, Cucumber-JVM 1,246 s, Cucumber-Ruby 1,077 s. As one process (the final tool): Behave
460 s; the other three shops were not timed as one process. On top of the 511 runs of the analysis come 54 coverage
runs and about 205 mutation runs (the Java time includes compiling every mutant). All four shops give the same strong or weak verdict
for all 27 redundant steps and 9 groups, and the check script still gives 98 right, 0 wrong.

## Behave (20 projects)

### snap

Behave, application: US food-aid benefits API. Features in `features`.

Whole project: about 51 min (4,597 runs).

```powershell
.\bdd-tool Projects_for_later\snap features --runner C:\gh\venv_app_snap\Scripts\python.exe
```

One small file (139 runs, about 80 s):

```powershell
.\bdd-tool Projects_for_later\snap features\ut.feature --runner C:\gh\venv_app_snap\Scripts\python.exe
```

### loveletter

Behave, application: card game (FastAPI). Features in `features`.

Whole project: about 2 min (188 runs).

```powershell
.\bdd-tool Projects_for_later\loveletter features --runner C:\gh\venv_app_loveletter\Scripts\python.exe
```

One small file (16 runs, about 10 s):

```powershell
.\bdd-tool Projects_for_later\loveletter features\princess.feature --runner C:\gh\venv_app_loveletter\Scripts\python.exe
```

### parcoursup

Behave, application: university admission algorithms. Features in `tests`.

Whole project: about 7 min (286 runs).

```powershell
.\bdd-tool Projects_for_later\parcoursup tests --runner C:\gh\venv_app_parcoursup\Scripts\python.exe
```

One small file (20 runs, about 16 s):

```powershell
.\bdd-tool Projects_for_later\parcoursup tests\ordreappel-4-1.feature --runner C:\gh\venv_app_parcoursup\Scripts\python.exe
```

### mqtt-io

Behave, application: IoT service (GPIO to MQTT). Features in `mqtt_io\tests\features`.

Whole project: about 48 min (1,743 runs).

```powershell
.\bdd-tool Projects_for_later\mqtt-io mqtt_io\tests\features --runner C:\gh\venv_app_mqtt-io\Scripts\python.exe
```

One small file (35 runs, about 40 s):

```powershell
.\bdd-tool Projects_for_later\mqtt-io mqtt_io\tests\features\server_init_sensor.feature --runner C:\gh\venv_app_mqtt-io\Scripts\python.exe
```

### onetime

Behave, application: one-time secret service. Features in `tests\behave_tests`.

Whole project: about 2 min (127 runs).

```powershell
.\bdd-tool Projects_for_later\onetime tests\behave_tests --runner C:\gh\venv_app_onetime\Scripts\python.exe
```

One small file (20 runs, about 17 s):

```powershell
.\bdd-tool Projects_for_later\onetime tests\behave_tests\features\secret_manager.feature --runner C:\gh\venv_app_onetime\Scripts\python.exe
```

### todone

Behave, application: to-do list CLI. Features in `todone\tests\features`.

Whole project: about 6 min (342 runs).

```powershell
.\bdd-tool Projects_for_later\todone todone\tests\features --runner C:\gh\venv_app_todone\Scripts\python.exe
```

One small file (30 runs, about 20 s):

```powershell
.\bdd-tool Projects_for_later\todone todone\tests\features\new.feature --runner C:\gh\venv_app_todone\Scripts\python.exe
```

### quizzer

Behave, application: quiz web app. Features in `features`.

Whole project: about 7 min (248 runs).

```powershell
.\bdd-tool Projects_for_later\quizzer features --runner C:\gh\venv_app_quizzer\Scripts\python.exe
```

One small file (10 runs, about 14 s):

```powershell
.\bdd-tool Projects_for_later\quizzer features\Study\StudentInitiatesQuiz.feature --runner C:\gh\venv_app_quizzer\Scripts\python.exe
```

### atmosphere

Behave, application: cloud CLI with a mock server. Features in `features`.

Settings first (in the same window):

```powershell
$env:PATH = "C:\gh\venv_app_atmosphere\Scripts;" + $env:PATH
```

Whole project: about 23 min (288 runs).

```powershell
.\bdd-tool Projects_for_later\atmosphere features --runner C:\gh\venv_app_atmosphere\Scripts\python.exe
```

One small file (12 runs, about 40 s):

```powershell
.\bdd-tool Projects_for_later\atmosphere features\cmdline.allocation_source.feature --runner C:\gh\venv_app_atmosphere\Scripts\python.exe
```

Afterwards (or close the window):

```powershell
$env:PATH = $env:PATH.Replace("C:\gh\venv_app_atmosphere\Scripts;", "")
```

### connect4

Behave, application: terminal game. Features in `features`.

Whole project: about 40 s (54 runs).

```powershell
.\bdd-tool Projects_for_later\connect4\Implementation features --runner C:\gh\venv_app_connect4\Scripts\python.exe
```

One small file (54 runs, about 30 s):

```powershell
.\bdd-tool Projects_for_later\connect4\Implementation features\connect_four.feature --runner C:\gh\venv_app_connect4\Scripts\python.exe
```

### jbom

Behave, application: KiCad bill-of-materials CLI. Features in `features`.

Settings first (in the same window):

```powershell
$env:PATH = "C:\gh\venv_app_jbom\Scripts;" + $env:PATH
$env:PYTHONUSERBASE = "C:\gh\jb_userbase"
```

Whole project: 3.7 h with 3 parts: 333 scenarios, 284 analysed, 327 of 989 steps redundant alone. 27 scenarios take longer than 60 s even with no step hidden (add `--timeout 180` to include them).

```powershell
.\bdd-tool Projects_for_later\jbom features --runner C:\gh\venv_app_jbom\Scripts\python.exe
```

One small file (10 runs, about 30 s):

```powershell
.\bdd-tool Projects_for_later\jbom features\bom\console_output.feature --runner C:\gh\venv_app_jbom\Scripts\python.exe
```

Afterwards (or close the window):

```powershell
$env:PATH = $env:PATH.Replace("C:\gh\venv_app_jbom\Scripts;", "")
Remove-Item Env:PYTHONUSERBASE
```

### automate-home

Behave, application: home automation. Features in `home\features`.

Whole project: about 1.9 h (4,609 runs).

```powershell
.\bdd-tool Projects_for_later\automate-home home\features --runner C:\gh\venv_ah\Scripts\python.exe
```

One small file (54 runs, about 70 s):

```powershell
.\bdd-tool Projects_for_later\automate-home home\features\sensor_alarm.feature --runner C:\gh\venv_ah\Scripts\python.exe
```

### pyadr

Behave, application: architecture decision records CLI. Features in `features`.

Settings first (in the same window):

```powershell
$env:PATH = "C:\gh\venv_pyadr\Scripts;" + $env:PATH
```

Whole project: about 55 min (826 runs).

```powershell
.\bdd-tool Projects_for_later\pyadr features --runner C:\gh\venv_pyadr\Scripts\python.exe
```

One small file (10 runs, about 12 s):

```powershell
.\bdd-tool Projects_for_later\pyadr features\pyadr\verifications_before_processing_proposed_adr.feature --runner C:\gh\venv_pyadr\Scripts\python.exe
```

Afterwards (or close the window):

```powershell
$env:PATH = $env:PATH.Replace("C:\gh\venv_pyadr\Scripts;", "")
```

### python-docx

Behave, library: Word files. Features in `features`.

Whole project: about 25 min (1,232 runs).

```powershell
.\bdd-tool Projects_for_later\python-docx features --runner C:\gh\venv_docx\Scripts\python.exe
```

One small file (26 runs, about 20 s):

```powershell
.\bdd-tool Projects_for_later\python-docx features\blk-add-paragraph.feature --runner C:\gh\venv_docx\Scripts\python.exe
```

### pyArchimate

Behave, library: ArchiMate models. Features in `tests\features`.

Whole project: about 41 min (1,249 runs).

```powershell
.\bdd-tool Projects_for_later\pyArchimate tests\features --runner C:\gh\venv_archimate\Scripts\python.exe
```

One small file (26 runs, about 40 s):

```powershell
.\bdd-tool Projects_for_later\pyArchimate tests\features\integration.feature --runner C:\gh\venv_archimate\Scripts\python.exe
```

### cel-python

Behave, library: CEL interpreter. Features in `features`.

Whole project: about 73 min (3,569 runs).

```powershell
.\bdd-tool Projects_for_later\cel-python features --runner C:\gh\venv_cel\Scripts\python.exe
```

One small file (24 runs, about 20 s):

```powershell
.\bdd-tool Projects_for_later\cel-python features\plumbing.feature --runner C:\gh\venv_cel\Scripts\python.exe
```

### quantarhei

Behave, library: quantum physics. Features in `tests\behave\features`.

Whole project: about 87 min (920 runs).

```powershell
.\bdd-tool Projects_for_later\quantarhei tests\behave\features --runner C:\gh\venv_quantarhei\Scripts\python.exe
```

One small file (26 runs, about 60 s):

```powershell
.\bdd-tool Projects_for_later\quantarhei tests\behave\features\superoperator.feature --runner C:\gh\venv_quantarhei\Scripts\python.exe
```

### behave-asl

Behave, BDD tool. Features in `features`.

Whole project: about 62 min (4,282 runs).

```powershell
.\bdd-tool Projects_for_later\behave-asl features --runner C:\gh\venv_ba\Scripts\python.exe
```

One small file (10 runs, about 6 s):

```powershell
.\bdd-tool Projects_for_later\behave-asl features\execution\intrinsics\format_with_lookups.feature --runner C:\gh\venv_ba\Scripts\python.exe
```

### behave

Behave, BDD tool (Behave's own suite). Features in `features`.

Settings first (in the same window):

```powershell
$env:PATH = "C:\gh\venv_behave_self\Scripts;" + $env:PATH
```

Whole project: 0.39 h with 3 parts: 536 scenarios, 416 analysed, 460 of 1,286 steps redundant alone. 106 of the 120 left out pass, but Behave's JSON report gives no status to scenarios in a `Rule:` that is not the last one of its file.

The tool before the cut crashed here with `--mutation` after 54 s: Behave's own code is the product in this
project, and a mutant in Behave's JSON report writer made a report the tool cannot read. Since the cut the
tool makes no mutants for Behave (`--mutation` gives the coverage only), so this cannot happen any more.

```powershell
.\bdd-tool Projects_for_later\behave features --runner C:\gh\venv_behave_self\Scripts\python.exe
```

One small file (16 runs, about 16 s):

```powershell
.\bdd-tool Projects_for_later\behave features\feature.exclude_from_run.feature --runner C:\gh\venv_behave_self\Scripts\python.exe
```

Afterwards (or close the window):

```powershell
$env:PATH = $env:PATH.Replace("C:\gh\venv_behave_self\Scripts;", "")
```

### behave-restful

Behave, BDD tool. Features in `features`.

Whole project: about 10 min (436 runs).

```powershell
.\bdd-tool Projects_for_later\behave-restful features --runner C:\gh\venv_br\Scripts\python.exe
```

One small file (10 runs, about 11 s):

```powershell
.\bdd-tool Projects_for_later\behave-restful features\features_lang\given\request_headers.feature --runner C:\gh\venv_br\Scripts\python.exe
```

### behave-pandas

Behave, BDD tool. Features in `features`.

Whole project: about 8 min (174 runs).

```powershell
.\bdd-tool Projects_for_later\behave-pandas features --runner C:\gh\venv_bp\Scripts\python.exe
```

One small file (18 runs, about 30 s):

```powershell
.\bdd-tool Projects_for_later\behave-pandas features\nullable_dtypes.feature --runner C:\gh\venv_bp\Scripts\python.exe
```

## Cucumber.js (10 projects)

### Pharaoh-js

Cucumber.js, application: strategy game. Features in `features`.

Whole project: about 1.6 h (3,942 runs).

```powershell
.\bdd-tool Projects_for_later\Pharaoh-js features
```

No small file was checked for this project.

### buddy

Cucumber.js, application: desktop assistant. Features in `specs`.

Settings first (in the same window):

```powershell
$env:NODE_OPTIONS = "--import tsx"
```

Whole project: no run yet; estimated about 16 h.

```powershell
.\bdd-tool Projects_for_later\buddy specs
```

One small file (10 runs, about 2 min):

```powershell
.\bdd-tool Projects_for_later\buddy specs\features\grouping-candidates.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:NODE_OPTIONS
```

### HowDone

Cucumber.js, application: task-tracking CLI. Features in `test\bdd\features`.

Settings first (in the same window):

```powershell
$env:NODE_OPTIONS = "--conditions=source"
$env:HOWDONE_BDD_RUNTIME = "source"
```

Whole project: about 2.2 h (1,032 runs).

```powershell
.\bdd-tool Projects_for_later\HowDone test\bdd\features
```

One small file (24 runs, about 60 s):

```powershell
.\bdd-tool Projects_for_later\HowDone test\bdd\features\diagnostics.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:NODE_OPTIONS
Remove-Item Env:HOWDONE_BDD_RUNTIME
```

### Gherklin

Cucumber.js, BDD tool: Gherkin linter. Features in `tests\acceptance\features`.

Settings first (in the same window):

```powershell
$env:NODE_OPTIONS = "--import tsx/esm"
```

Whole project: about 33 min (518 runs).

```powershell
.\bdd-tool Projects_for_later\Gherklin tests\acceptance\features
```

One small file (10 runs, about 20 s):

```powershell
.\bdd-tool Projects_for_later\Gherklin tests\acceptance\features\no-dupe-features.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:NODE_OPTIONS
```

### veggies

Cucumber.js, BDD tool: step library. Features in `tests\functional\features`.

Whole project: about 13 min (252 runs).

```powershell
.\bdd-tool Projects_for_later\veggies tests\functional\features
```

One small file (8 runs, about 17 s):

```powershell
.\bdd-tool Projects_for_later\veggies tests\functional\features\state\state.feature
```

### finitio.js

Cucumber.js, library: data validation language. Features in `features`.

Whole project: about 45 min (1,249 runs).

```powershell
.\bdd-tool C:\gh\js\finitio.js features
```

One small file (12 runs, about 16 s):

```powershell
.\bdd-tool C:\gh\js\finitio.js features\finitio\dressing\tuple-type-with-typed-extra.feature
```

### wizard

Cucumber.js, application: Amplitude setup wizard CLI. Features in `features`.

Whole project: about 54 min (1,057 runs).

```powershell
.\bdd-tool C:\gh\js\wizard features
```

One small file (16 runs, about 30 s):

```powershell
.\bdd-tool C:\gh\js\wizard features\08-outro.feature
```

### security-action

Cucumber.js, application: Brave security GitHub Action. Features in `features`.

Whole project: about 2.7 h (3,343 runs).

```powershell
.\bdd-tool C:\gh\js\security-action features
```

One small file (42 runs, about 80 s):

```powershell
.\bdd-tool C:\gh\js\security-action features\pull_request_changed_files.feature
```

### scrybble

Cucumber.js, application: Obsidian plugin. Features in `features`.

Whole project: about 70 min (220 runs).

```powershell
.\bdd-tool C:\gh\js\scrybble features
```

One small file (36 runs, about 6 min):

```powershell
.\bdd-tool C:\gh\js\scrybble features\navigation.feature
```

### quick-translate

Cucumber.js, application: translation app (small). Features in `features`.

Whole project: about 90 s (40 runs).

```powershell
.\bdd-tool C:\gh\js\quick-translate features
```

One small file (40 runs, about 50 s):

```powershell
.\bdd-tool C:\gh\js\quick-translate features\target_import.feature
```

## Cucumber-JVM (10 projects)

### epubcheck

Cucumber-JVM, application: EPUB validator (W3C). Features in `src\test\resources`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: no run yet; estimated about 29 h.

```powershell
.\bdd-tool Projects_for_later\epubcheck src\test\resources
```

One small file (7 runs, about 50 s):

```powershell
.\bdd-tool Projects_for_later\epubcheck src\test\resources\epub-previews\previews-package-document.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### liquibase-linter-core

Cucumber-JVM, tool: Liquibase linter. Features in `src\test\features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 54 min (825 runs).

```powershell
.\bdd-tool C:\gh\jvm\liquibase-linter\liquibase-linter-core src\test\features
```

One small file (51 runs, about 3 min):

```powershell
.\bdd-tool C:\gh\jvm\liquibase-linter\liquibase-linter-core src\test\features\rule-condition-matches-context.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### eforms-sdk-analyzer

Cucumber-JVM, application: EU eForms SDK analyzer. Features in `src\test\resources\eu\europa\ted\eforms\sdk\analysis\cucumber`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 2.5 h (2,276 runs).

```powershell
.\bdd-tool C:\gh\jvm\eforms-sdk-analyzer src\test\resources\eu\europa\ted\eforms\sdk\analysis\cucumber
```

One small file (12 runs, about 30 s):

```powershell
.\bdd-tool C:\gh\jvm\eforms-sdk-analyzer src\test\resources\eu\europa\ted\eforms\sdk\analysis\cucumber\tedefo-2206.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### java-sdk

Cucumber-JVM, library: OpenFeature SDK. Features in `spec\specification\assets\gherkin`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 71 min (570 runs).

```powershell
.\bdd-tool C:\gh\jvm\java-sdk spec\specification\assets\gherkin
```

One small file (54 runs, about 4 min):

```powershell
.\bdd-tool C:\gh\jvm\java-sdk spec\specification\assets\gherkin\hooks.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### markdown-to-asciidoc

Cucumber-JVM, library: Markdown to AsciiDoc. Features in `src\test\resources`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 23 min (483 runs).

```powershell
.\bdd-tool C:\gh\jvm\markdown-to-asciidoc src\test\resources
```

One small file (24 runs, about 40 s):

```powershell
.\bdd-tool C:\gh\jvm\markdown-to-asciidoc src\test\resources\nl\jworks\markdown_to_asciidoc\paragraphs.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### 02160_roborally

Cucumber-JVM, application: RoboRally game (student project). Features in `src\test\resources\featureFiles`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 52 min (355 runs).

```powershell
.\bdd-tool C:\gh\jvm\02160_roborally src\test\resources\featureFiles
```

One small file (32 runs, about 3 min):

```powershell
.\bdd-tool C:\gh\jvm\02160_roborally src\test\resources\featureFiles\Interaction.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### ProjektStyring02161

Cucumber-JVM, application: project planning (student project). Features in `features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 1.8 h (3,057 runs).

```powershell
.\bdd-tool C:\gh\jvm\ProjektStyring02161 features
```

One small file (83 runs, about 2 min):

```powershell
.\bdd-tool C:\gh\jvm\ProjektStyring02161 features\Projekt\omdoeb_Projekt.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### 02161-Exam-Project

Cucumber-JVM, application: project planning (student project). Features in `features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 56 min (1,582 runs).

```powershell
.\bdd-tool C:\gh\jvm\02161-Exam-Project features
```

One small file (60 runs, about 90 s):

```powershell
.\bdd-tool C:\gh\jvm\02161-Exam-Project features\getRegisteredTime.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### 02161-Software-Engineering-Project

Cucumber-JVM, application: project management (student project). Features in `features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: about 53 min (1,752 runs).

```powershell
.\bdd-tool C:\gh\jvm\02161-Software-Engineering-Project features
```

One small file (8 runs, about 13 s):

```powershell
.\bdd-tool C:\gh\jvm\02161-Software-Engineering-Project features\project-features\assign_project_leader.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### arcadedb-engine

Cucumber-JVM, application: ArcadeDB graph database (openCypher TCK, 3,897 scenario runs). Features in `src\test\resources\opencypher\tck\features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo -Dmaven.buildNumber.skip=true"
```

Whole project: no run yet; estimated about 17 h.

```powershell
.\bdd-tool C:\gh\jvm\arcadedb\engine src\test\resources\opencypher\tck\features
```

One small file (10 runs, about 30 s):

```powershell
.\bdd-tool C:\gh\jvm\arcadedb\engine src\test\resources\opencypher\tck\features\clauses\merge\Merge8.feature
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

## Cucumber-Ruby (14 projects)

### citeproc

Cucumber-Ruby, library: citation processor. Features in `features`.

Whole project: no run yet; estimated about 19 h.

```powershell
.\bdd-tool C:\gh\rb\citeproc features
```

One small file (3 runs, about 16 s):

```powershell
.\bdd-tool C:\gh\rb\citeproc features\affix\CommaAfterQuote.feature
```

### jekyll-scholar

Cucumber-Ruby, plugin for Jekyll. Features in `features`.

Whole project: run it as one process (`.\bdd-tool`), with nothing else at the same time. Its tests delete and make again one fixed
folder, `%TEMP%\jekyll`, before every scenario, so parts running at the same time disturb each other (40 of 153
left out with 3 parts, 36 of them pass alone). The run with 1 part (11.7 h)
(`C:\gh\night_6_Dec\serial_jekyll-scholar`): 153 scenarios, 149 analysed, 4 left out (they fail alone), 81 of 850 steps
redundant alone. 11.7 h, but the laptop was asleep for about 3 h of it, so about 9 h of real work.

```powershell
.\bdd-tool C:\gh\rb\jekyll-scholar features
```

One small file (75 runs, about 8 min):

```powershell
.\bdd-tool C:\gh\rb\jekyll-scholar features\removeduplicate.feature
```

### carrierwave

Cucumber-Ruby, library: file uploads. Features in `features`.

Whole project: about 3.7 h (1,405 runs).

```powershell
.\bdd-tool C:\gh\rb\carrierwave features
```

One small file (72 runs, about 12 min):

```powershell
.\bdd-tool C:\gh\rb\carrierwave features\file_storage.feature
```

### hiera-eyaml

Cucumber-Ruby, application: encrypted config. Features in `features`.

Whole project: about 78 min (539 runs).

```powershell
.\bdd-tool C:\gh\rb\hiera-eyaml features
```

One small file (16 runs, about 2 min):

```powershell
.\bdd-tool C:\gh\rb\hiera-eyaml features\config.feature
```

### reek

Cucumber-Ruby, application: code smell detector. Features in `features`.

Whole project: 0.68 h with 3 parts (bdd-tool-parallel.py): 109 scenarios, all analysed, 44 of 294 steps redundant alone.

```powershell
.\bdd-tool C:\gh\rb\reek features
```

One small file (30 runs, about 5 min):

```powershell
.\bdd-tool C:\gh\rb\reek features\configuration_files\mix_accept_reject_setting.feature
```

### middleman-core

Cucumber-Ruby, application: static site generator. Features in `features`.

Settings first (in the same window):

```powershell
$env:BUNDLE_GEMFILE = "C:\gh\rb\middleman\Gemfile"
$env:BUNDLE_PATH = "C:\gh\rb\middleman\vendor\bundle"
```

Whole project: no run yet; estimated about 19 h.

```powershell
.\bdd-tool C:\gh\rb\middleman\middleman-core features --framework cucumber-ruby
```

One small file (10 runs, about 2 min):

```powershell
.\bdd-tool C:\gh\rb\middleman\middleman-core features\automatic_alt_tags.feature --framework cucumber-ruby
```

Afterwards (or close the window):

```powershell
Remove-Item Env:BUNDLE_GEMFILE
Remove-Item Env:BUNDLE_PATH
```

### stoplight

Cucumber-Ruby, library: circuit breaker. Features in `features`.

Whole project: 3.9 h with 3 parts: 118 scenarios, 31 analysed. The 55 in `features\admin` are kept out by the project's own profile (they need Redis); 32 others need a Redis server too.

```powershell
.\bdd-tool C:\gh\rb2\stoplight features
```

One small file (10 runs, about 2 min):

```powershell
.\bdd-tool C:\gh\rb2\stoplight features\stoplight\telemetry.feature
```

### rspec-expectations

Cucumber-Ruby, library. Features in `features`.

Settings first (in the same window):

```powershell
$env:BUNDLE_GEMFILE = "C:\gh\rb2\rspec\Gemfile"
$env:BUNDLE_PATH = "C:\gh\rb2\rspec\vendor\bundle"
```

Whole project: about 83 min (772 runs).

```powershell
.\bdd-tool C:\gh\rb2\rspec\rspec-expectations features --framework cucumber-ruby
```

One small file (12 runs, about 70 s):

```powershell
.\bdd-tool C:\gh\rb2\rspec\rspec-expectations features\built_in_matchers\all.feature --framework cucumber-ruby
```

Afterwards (or close the window):

```powershell
Remove-Item Env:BUNDLE_GEMFILE
Remove-Item Env:BUNDLE_PATH
```

### rspec-mocks

Cucumber-Ruby, library. Features in `features`.

Settings first (in the same window):

```powershell
$env:BUNDLE_GEMFILE = "C:\gh\rb2\rspec\Gemfile"
$env:BUNDLE_PATH = "C:\gh\rb2\rspec\vendor\bundle"
```

Whole project: about 1.8 h (765 runs).

```powershell
.\bdd-tool C:\gh\rb2\rspec\rspec-mocks features --framework cucumber-ruby
```

One small file (10 runs, about 60 s):

```powershell
.\bdd-tool C:\gh\rb2\rspec\rspec-mocks features\outside_rspec\any_test_framework.feature --framework cucumber-ruby
```

Afterwards (or close the window):

```powershell
Remove-Item Env:BUNDLE_GEMFILE
Remove-Item Env:BUNDLE_PATH
```

### rspec-core

Cucumber-Ruby, library. Features in `features`.

Settings first (in the same window):

```powershell
$env:BUNDLE_GEMFILE = "C:\gh\rb2\rspec\Gemfile"
$env:BUNDLE_PATH = "C:\gh\rb2\rspec\vendor\bundle"
```

Whole project: 1.5 h with 3 parts at the same time (earlier tool); 285 of 295 scenarios analysed, the 10
left out fail on Windows (bisect, rake task paths, glob unions, shell quoting).

```powershell
.\bdd-tool C:\gh\rb2\rspec\rspec-core features --framework cucumber-ruby
```

One small file (10 runs, about 60 s):

```powershell
.\bdd-tool C:\gh\rb2\rspec\rspec-core features\command_line\require_option.feature --framework cucumber-ruby
```

Afterwards (or close the window):

```powershell
Remove-Item Env:BUNDLE_GEMFILE
Remove-Item Env:BUNDLE_PATH
```

### cucumber-ruby

Cucumber-Ruby, BDD tool. Features in `features`.

Whole project: no run yet; estimated about 19 h.

```powershell
.\bdd-tool C:\gh\rb\cucumber-ruby features
```

One small file (6 runs, about 30 s):

```powershell
.\bdd-tool C:\gh\rb\cucumber-ruby features\docs\cli\backtraces.feature
```

### cuke_modeler

Cucumber-Ruby, BDD tool. Features in `testing\cucumber\features`.

Whole project: 0.52 h with 3 parts: 119 scenarios, all analysed, 52 of 459 steps redundant alone.

```powershell
.\bdd-tool C:\gh\rb\cuke_modeler testing\cucumber\features
```

One small file (12 runs, about 50 s):

```powershell
.\bdd-tool C:\gh\rb\cuke_modeler testing\cucumber\features\analysis\step_comparison.feature
```

### cql

Cucumber-Ruby, BDD tool. Features in `testing\cucumber\features`.

Whole project: about 1.9 h (1,077 runs).

```powershell
.\bdd-tool C:\gh\rb\cql testing\cucumber\features
```

One small file (10 runs, about 50 s):

```powershell
.\bdd-tool C:\gh\rb\cql testing\cucumber\features\dsl.feature
```

### cuke_linter

Cucumber-Ruby, BDD tool. Features in `testing\cucumber\features`.

Whole project: about 2.0 h (934 runs).

```powershell
.\bdd-tool C:\gh\rb\cuke_linter testing\cucumber\features
```

One small file (10 runs, about 50 s):

```powershell
.\bdd-tool C:\gh\rb\cuke_linter testing\cucumber\features\configuration\locally_scoping_linters.feature
```

## More projects added (16 projects)

From the two candidate batches (`C:\gh\cand_4_Dec`, `C:\gh\cand_4_Dec_b`; README.txt in each). "Baseline" = every scenario run once, unchanged (`--baseline-only`). The whole-project runs started in `C:\gh\night_4_Dec` (all except ridrs.app).

### behavex

Behave, BDD tool (Behave wrapper). Features in `tests\features`.

Settings first (in the same window):

```powershell
$env:PATH = "C:\gh\cand_4_Dec\behavex\.venv\Scripts;" + $env:PATH
```

Baseline: 204 scenarios, 199 pass alone (924 s, one file at a time).

Only the 35 files directly in `tests\features`, one file at a time (the sub folders are test data that its steps run). Close the window afterwards (PATH).

```powershell
Get-ChildItem C:\gh\cand_4_Dec\behavex\tests\features\*.feature | ForEach-Object { .\bdd-tool C:\gh\cand_4_Dec\behavex "tests\features\$($_.Name)" --runner C:\gh\cand_4_Dec\behavex\.venv\Scripts\python.exe }
```

### cucumber-js-tsflow

Cucumber.js, BDD tool (TypeScript bindings). Features in `cucumber-tsflow-specs\features`.

Baseline: 52 scenarios, 50 pass alone (489 s).

Run it ALONE, with nothing else busy on the laptop: its steps start a nested Cucumber run, which goes over the 5 s step limit when the laptop is busy (with 3 parts at once only 7 of 52 passed). Alone, 48 of 52 passed with the earlier tool; in the run of the 73 older projects (tool before the cut) 44 of 52 failed even when it ran alone.

```powershell
.\bdd-tool C:\gh\cand_4_Dec\cucumber-js-tsflow cucumber-tsflow-specs\features
```

### ridrs.app

Cucumber.js, application: indoor cycling platform. Features in `tests\features`.

Settings first (in the same window):

```powershell
$env:NODE_OPTIONS = "--import tsx"
```

Baseline: 1574 scenarios, 811 pass alone (11293 s with 3 parts).

755 scenarios tagged @ui are left out (the project runs them with its second profile "ui"). The whole project needs about 35 h of runs: expect more than a day.

```powershell
.\bdd-tool C:\gh\cand_4_Dec\ridrs.app tests\features
```

Afterwards (or close the window):

```powershell
Remove-Item Env:NODE_OPTIONS
```

### cucumber-jutils

Cucumber-JVM, BDD tool (step utilities). Features in `src\test\resources\features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Baseline: 98 scenarios, 96 pass alone (217 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\cucumber-jutils src\test\resources\features --glue com.cucumber.utils
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### example-project

Cucumber-JVM, BDD tool (example of the Cucable Maven plugin). Features in `src\test\resources\features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Baseline: 28 scenarios, 28 pass alone (210 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec_b\cucable-plugin\example-project src\test\resources\features --glue steps
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### jekyll

Cucumber-Ruby, application: static site generator (Islam's list). Features in `features`.

Baseline: 289 scenarios, 289 pass alone (1847 s with 3 parts).

Whole project: about 18 h as one process.

```powershell
.\bdd-tool C:\gh\cand_4_Dec_b\jekyll features
```

### asciidoctor

Cucumber-Ruby, application: AsciiDoc processor (Islam's list). Features in `features`.

Baseline: 59 scenarios, 59 pass alone (260 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec_b\asciidoctor features
```

### pio

Cucumber-Ruby, library: network packets. Features in `features`.

Baseline: 275 scenarios, 270 pass alone (1187 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec_b\pio features
```

### uk_account_validator

Cucumber-Ruby, library: UK bank accounts. Features in `features`.

Baseline: 20 scenarios, 20 pass alone (69 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec_b\uk_account_validator features
```

### ftpd

Cucumber-Ruby, library: FTP server. Features in `features\ftp_server`.

Baseline: 270 scenarios, 155 pass alone (253 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\ftpd features\ftp_server
```

### bibtex-ruby

Cucumber-Ruby, library: BibTeX. Features in `features`.

Baseline: 33 scenarios, 33 pass alone (68 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\bibtex-ruby features
```

### edtf-ruby

Cucumber-Ruby, library: EDTF dates. Features in `features`.

Baseline: 35 scenarios, 35 pass alone (67 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\edtf-ruby features
```

### gimme

Cucumber-Ruby, library: test doubles. Features in `features`.

Baseline: 27 scenarios, 24 pass alone (46 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\gimme features
```

### cuke_cataloger

Cucumber-Ruby, BDD tool. Features in `testing\cucumber\features`.

Baseline: 50 scenarios, 50 pass alone (54 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\cuke_cataloger testing\cucumber\features
```

### Macros4Cuke

Cucumber-Ruby, BDD tool (macro steps). Features in `features`.

Baseline: 19 scenarios, 9 pass alone (28 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\Macros4Cuke features
```

### active_cucumber

Cucumber-Ruby, BDD tool (ActiveRecord steps). Features in `features`.

Baseline: 36 scenarios, 36 pass alone (127 s with 3 parts).

```powershell
.\bdd-tool C:\gh\cand_4_Dec\active_cucumber features
```

## Projects added with `--glue`

### flight-booking-clean-architecture

Cucumber-JVM, application: flight booking (Spring Boot). Features in `src\test\resources\features`.

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: 7 min with 3 parts (earlier tool); 6 of 10 scenarios analysed, 10 of 13 steps redundant alone.
Left out: 1 calls the outside Skypicker service, 3 do not pass alone.

```powershell
.\bdd-tool C:\gh\jvm\flight-booking-clean-architecture src\test\resources\features --glue org.pt.flightbooking
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### java-algorand-sdk

Cucumber-JVM, library: Algorand SDK. Only the unit features (the integration features need an Algorand node).

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

Whole project: 0.57 h with 3 parts (earlier tool); 113 of 134 scenarios analysed, 73 of 322 steps redundant
alone. 17 of the 21 left out have tags that are not in the project's own `src\test\unit.tags`, so the project does not
run them either.

```powershell
.\bdd-tool C:\gh\jvm\java-algorand-sdk src\test\resources\com\algorand\algosdk\unit --glue com.algorand.algosdk.unit --glue com.algorand.algosdk.cucumber.shared
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

### up-java

Cucumber-JVM, library: Eclipse uProtocol. Features in `up-spec\basics`. Its uuid and uuri step code share a step text,
so every feature file runs alone with its own glue (5 runs). About 2 min per file with 3 parts; 8 scenarios,
all analysed, 2 of 22 steps redundant alone (joined into reports\up-java.txt by C:\gh\night_6_Dec\collect_6_Dec.py).

Settings first (in the same window):

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

```powershell
.\bdd-tool C:\gh\jvm\up-java up-spec\basics\uuid_protobuf_serialization.feature --glue org.eclipse.uprotocol.uuid
```

```powershell
.\bdd-tool C:\gh\jvm\up-java up-spec\basics\uuid_string_serialization.feature --glue org.eclipse.uprotocol.uuid
```

```powershell
.\bdd-tool C:\gh\jvm\up-java up-spec\basics\uuri_pattern_matching.feature --glue org.eclipse.uprotocol.uri
```

```powershell
.\bdd-tool C:\gh\jvm\up-java up-spec\basics\uuri_protobuf_serialization.feature --glue org.eclipse.uprotocol.uri
```

```powershell
.\bdd-tool C:\gh\jvm\up-java up-spec\basics\uuri_uri_serialization.feature --glue org.eclipse.uprotocol.uri
```

Afterwards (or close the window):

```powershell
Remove-Item Env:MAVEN_OPTS
```

## New projects from the deeper search (36 projects)

From the deeper search (`C:\Users\PC\Desktop\BDD\Project_search_11_Dec`; made with AI help). Every project is
in `C:\gh\cand_11_Dec\NAME`; the list, with the reasons for the 249 that are out, is `C:\gh\cand_11_Dec\README.md`.
"Baseline" = every scenario run 3 times unchanged (`--baseline-only --baseline-runs 3`). "Whole project" =
the run with the final tool and `--mutation` (`C:\gh\night_14_Dec`), 5 projects at a time on a
busy laptop, so one project alone is faster (that run used the tool before the cut, so it also has coverage
for Cucumber.js and Cucumber-Ruby and mutants for all four). The commands below are without `--mutation`; add
`--coverage` (Behave) or `--mutation` (Cucumber-JVM) to get the RQ3 sheets.

Settings first, by framework (in the same window; then the project's own lines, if it has any):

- Behave: `$env:PYTHONUTF8 = "1"` and the project's `.venv\Scripts` first on PATH (given with each project). The
  runner is the project's `.venv`, found by itself. Afterwards: close the window.
- Cucumber.js: nothing.
- Cucumber-JVM:

```powershell
$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"
```

- Cucumber-Ruby: one shared gem folder, and Ruby 3.4 needs some former default gems on RUBYLIB (nothing is
  downloaded, the projects are not changed):

```powershell
$env:BUNDLE_PATH = "C:\gh\cand_11_Dec\_gems"
$env:BUNDLER_VERSION = "2.6.9"
$env:RUBYLIB = "C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\abbrev-0.1.2\lib;C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\base64-0.2.0\lib;C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\csv-3.3.2\lib;C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\drb-2.2.1\lib;C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\getoptlong-0.2.1\lib;C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\mutex_m-0.3.0\lib;C:\gh\tools\ruby34\lib\ruby\gems\3.4.0\gems\observer-0.1.2\lib"
```

Afterwards (or close the window), before an older Ruby project, which needs its own `vendor\bundle`:

```powershell
Remove-Item Env:BUNDLE_PATH, Env:BUNDLER_VERSION, Env:RUBYLIB
```

### Behave (6 projects)

#### DCOP-Decentralised-Control-of-Intelligent-Devices

Behave. Repository: muglyon/DCOP-Decentralised-Control-of-Intelligent-Devices. Features in `app\features`.

Baseline: 31 scenarios, 30 pass alone with the same result in all 3 runs.
Whole project: 12 min; 31 of 31 scenarios analysed, 12 of 67 steps redundant alone.

Some verdicts depend on chance: the rooms get random devices (no seed), so a step can look redundant in one run and not in another (progress notes 3.4.4).

Settings first (in the same window):

```powershell
$env:PYTHONUTF8 = "1"
$env:PATH = "C:\gh\cand_11_Dec\DCOP-Decentralised-Control-of-Intelligent-Devices\.venv\Scripts;" + $env:PATH
$env:PYTHONPATH = "C:\gh\cand_11_Dec\DCOP-Decentralised-Control-of-Intelligent-Devices\app"
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\DCOP-Decentralised-Control-of-Intelligent-Devices app\features
```

Afterwards: `Remove-Item Env:PYTHONPATH` (or close the window).

#### endless-python-sdk

Behave. Repository: sabma-labs/endless-python-sdk. Features in `features`.

Baseline: 34 scenarios, 34 pass alone with the same result in all 3 runs.
Whole project: 7 min; 34 of 34 scenarios analysed, 2 of 68 steps redundant alone.

Settings first (in the same window):

```powershell
$env:PYTHONUTF8 = "1"
$env:PATH = "C:\gh\cand_11_Dec\endless-python-sdk\.venv\Scripts;" + $env:PATH
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\endless-python-sdk features
```

#### obsidian-to-notion

Behave. Repository: JimBarrows/obsidian-to-notion. Features in `tests\integration\features`.

Baseline: 82 scenarios, 37 pass alone with the same result in all 3 runs.
Whole project: 25 min; 38 of 82 scenarios analysed, 6 of 126 steps redundant alone.

Settings first (in the same window):

```powershell
$env:PYTHONUTF8 = "1"
$env:PATH = "C:\gh\cand_11_Dec\obsidian-to-notion\.venv\Scripts;" + $env:PATH
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\obsidian-to-notion tests\integration\features
```

#### python-pptx

Behave. Repository: scanny/python-pptx. Features in `features`.

Baseline: 371 scenarios, 371 pass alone with the same result in all 3 runs.
Whole project: 1.5 h; 371 of 371 scenarios analysed, 12 of 553 steps redundant alone.

Settings first (in the same window):

```powershell
$env:PYTHONUTF8 = "1"
$env:PATH = "C:\gh\cand_11_Dec\python-pptx\.venv\Scripts;" + $env:PATH
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\python-pptx features
```

#### terminalDrawerPython

Behave. Repository: benno0810/terminalDrawerPython. Features in `features`.

Baseline: 20 scenarios, 20 pass alone with the same result in all 3 runs.
Whole project: 9 min; 20 of 20 scenarios analysed, 4 of 75 steps redundant alone.

Settings first (in the same window):

```powershell
$env:PYTHONUTF8 = "1"
$env:PATH = "C:\gh\cand_11_Dec\terminalDrawerPython\.venv\Scripts;" + $env:PATH
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\terminalDrawerPython features
```

#### valid8r

Behave. Repository: mikelane/valid8r. Features in `tests\bdd\features`.

Baseline: 452 scenarios, 433 pass alone with the same result in all 3 runs.
Whole project: 12.7 h; 435 of 452 scenarios analysed, 560 of 1472 steps redundant alone.

Most of its redundant steps are "... is available" Givens.

Settings first (in the same window):

```powershell
$env:PYTHONUTF8 = "1"
$env:PATH = "C:\gh\cand_11_Dec\valid8r\.venv\Scripts;" + $env:PATH
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\valid8r tests\bdd\features
```

### Cucumber.js (4 projects)

#### app

Cucumber.js. Repository: repository-settings/app. Features in `test\integration\features`.

Baseline: 55 scenarios, 52 pass alone with the same result in all 3 runs.

**Left out of the runs.** When the tool hides a Given that registers a mock handler, its tests send real requests to api.github.com (its msw server lets unhandled requests through). Run it only if you accept that. Full check (with 3 parts): 52 of 55 scenarios analysed, 10 of 137 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\app test\integration\features
```

#### github-actions-node-ci

Cucumber.js. Repository: form8ion/github-actions-node-ci. Features in `test\integration\features`.

Baseline: 25 scenarios, 25 pass alone with the same result in all 3 runs.
Whole project: 3.2 h; 15 of 25 scenarios analysed, 9 of 46 steps redundant alone.

All 25 scenarios were analysed; with 5 projects at once, 10 baseline runs took longer than 60 s (`--timeout 180` may bring them back).

```powershell
.\bdd-tool C:\gh\cand_11_Dec\github-actions-node-ci test\integration\features
```

#### javascript

Cucumber.js. Repository: form8ion/javascript. Features in `test\integration\features`.

Baseline: 79 scenarios, 36 pass alone with the same result in all 3 runs.
Whole project: 10.8 h; 34 of 79 scenarios analysed, 70 of 207 steps redundant alone.

Run it alone: many of its steps are close to Cucumber.js's 5 s step limit, so on a busy laptop scenarios are lost.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\javascript test\integration\features
```

#### project

Cucumber.js. Repository: form8ion/project. Features in `test\integration\features`.

Baseline: 24 scenarios, 19 pass alone with the same result in all 3 runs.
Whole project: 4.4 h; 13 of 24 scenarios analysed, 15 of 52 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\project test\integration\features
```

### Cucumber-JVM (13 projects)

#### acousticrules

Cucumber-JVM. Repository: Framstag/acousticrules. Features in `src\test\resources\com\framstag\acousticrules`.

Baseline: 44 scenarios, 44 pass alone with the same result in all 3 runs.
Whole project: 1.0 h; 44 of 44 scenarios analysed, 10 of 94 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\acousticrules src\test\resources\com\framstag\acousticrules
```

#### back-end-framework

Cucumber-JVM. Repository: NTTData-QA/back-end-framework. Features in `src\test\resources\features`.

Baseline: 24 scenarios, 24 pass alone with the same result in all 3 runs.
Whole project: 3.0 h; 24 of 24 scenarios analysed, 18 of 74 steps redundant alone.

Spring Boot on a fixed port: never run two copies of it (or it and e-lesson) at the same time.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\back-end-framework src\test\resources\features
```

#### e-lesson

Cucumber-JVM. Repository: krzykrucz/e-lesson. Features in `src\test\resources\com\krzykrucz\elesson\currentlesson\domain`.

Baseline: 23 scenarios, 23 pass alone with the same result in all 3 runs.
Whole project: 32 min; 23 of 23 scenarios analysed, 8 of 94 steps redundant alone.

Its step code is Kotlin, so the glue package is given.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\e-lesson src\test\resources\com\krzykrucz\elesson\currentlesson\domain --glue com.krzykrucz.elesson.currentlesson.domain
```

#### EventPlanner

Cucumber-JVM. Repository: elJalieh/EventPlanner. Features in `MyFeatures`.

Baseline: 35 scenarios, 35 pass alone with the same result in all 3 runs.
Whole project: 59 min; 35 of 35 scenarios analysed, 53 of 78 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\EventPlanner MyFeatures
```

#### finalfit

Cucumber-JVM. Repository: raswafafit/finalfit. Features in `src\feature`.

Baseline: 41 scenarios, 37 pass alone with the same result in all 3 runs.
Whole project: 1.8 h; 37 of 41 scenarios analysed, 68 of 119 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\finalfit src\feature
```

#### generic-webhook-trigger-plugin

Cucumber-JVM. Repository: jenkinsci/generic-webhook-trigger-plugin. Features in `src\test\resources\org\jenkinsci\plugins\gwt\bdd`.

Baseline: 32 scenarios, 32 pass alone with the same result in all 3 runs.
Whole project: 1.6 h; 32 of 32 scenarios analysed, 21 of 160 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\generic-webhook-trigger-plugin src\test\resources\org\jenkinsci\plugins\gwt\bdd
```

#### New_Car_acce

Cucumber-JVM. Repository: MaiOrgan/New_Car_acce. Features in `src\test\resources\features`.

Baseline: 26 scenarios, 26 pass alone with the same result in all 3 runs.
Whole project: 1.3 h; 26 of 26 scenarios analysed, 44 of 65 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\New_Car_acce src\test\resources\features
```

#### PokeRally

Cucumber-JVM. Repository: ninerkuni/PokeRally. Features in `src\test\resources\featureFiles`.

Baseline: 43 scenarios, 43 pass alone with the same result in all 3 runs.
Whole project: 2.2 h; 43 of 43 scenarios analysed, 82 of 238 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\PokeRally src\test\resources\featureFiles
```

#### request-validator

Cucumber-JVM. Repository: SeunMatt/request-validator. Features in `src\test\resources\features`.

Baseline: 34 scenarios, 34 pass alone with the same result in all 3 runs.
Whole project: 2.0 h; 34 of 34 scenarios analysed, 68 of 122 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\request-validator src\test\resources\features
```

#### SW-Project

Cucumber-JVM. Repository: SWProjectForFitnessProgram/SW-Project. Features in `src\test\java\Features`.

Baseline: 54 scenarios, 51 pass alone with the same result in all 3 runs.
Whole project: 2.2 h; 51 of 54 scenarios analysed, 88 of 135 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\SW-Project src\test\java\Features
```

#### Sweet_Management

Cucumber-JVM. Repository: NewSweetOrg/Sweet_Management. Features in `Features`.

Baseline: 28 scenarios, 27 pass alone with the same result in all 3 runs.
Whole project: 34 min; 27 of 28 scenarios analysed, 34 of 67 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\Sweet_Management Features
```

#### Sweet_mgt_sys

Cucumber-JVM. Repository: sweet18-8-2024/Sweet_mgt_sys. Features in `cases`.

Baseline: 45 scenarios, 43 pass alone with the same result in all 3 runs.
Whole project: 1.3 h; 43 of 45 scenarios analysed, 54 of 67 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\Sweet_mgt_sys cases
```

#### tennis-cucumber

Cucumber-JVM. Repository: paschyz/tennis-cucumber. Features in `src\test\resources\hellocucumber\features`.

Baseline: 27 scenarios, 27 pass alone with the same result in all 3 runs.
Whole project: 1.0 h; 27 of 27 scenarios analysed, 26 of 94 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\tennis-cucumber src\test\resources\hellocucumber\features
```

### Cucumber-Ruby (13 projects)

#### citeproc-ruby

Cucumber-Ruby. Repository: inukshuk/citeproc-ruby. Features in `features`.

Baseline: 32 scenarios, 25 pass alone with the same result in all 3 runs.
Whole project: 1.2 h; 25 of 32 scenarios analysed, 3 of 56 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\citeproc-ruby features
```

#### config-me

Cucumber-Ruby. Repository: cheef/config-me. Features in `features`.

Baseline: 22 scenarios, 21 pass alone with the same result in all 3 runs.
Whole project: 54 min; 21 of 22 scenarios analysed, 20 of 55 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\config-me features
```

#### contracts.ruby

Cucumber-Ruby. Repository: egonSchiele/contracts.ruby. Features in `features`.

Baseline: 88 scenarios, 86 pass alone with the same result in all 3 runs.
Whole project: 2.7 h; 86 of 88 scenarios analysed, 22 of 262 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\contracts.ruby features
```

#### dozuki

Cucumber-Ruby. Repository: jamesalmond/dozuki. Features in `features`.

Baseline: 32 scenarios, 31 pass alone with the same result in all 3 runs.
Whole project: 44 min; 31 of 32 scenarios analysed, 0 of 62 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\dozuki features
```

#### finitio-rb

Cucumber-Ruby. Repository: enspirit/finitio-rb. Features in `features\finitio`.

Baseline: 150 scenarios, 150 pass alone with the same result in all 3 runs.
Whole project: 4.7 h; 150 of 150 scenarios analysed, 27 of 281 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\finitio-rb features\finitio
```

#### judges

Cucumber-Ruby. Repository: yegor256/judges. Features in `features`.

Baseline: 54 scenarios, 54 pass alone with the same result in all 3 runs.
Whole project: 2.6 h; 52 of 54 scenarios analysed, 25 of 64 steps redundant alone.

Some verdicts depend on files that earlier checks left in the one project copy (hiding "Given I make a temp directory"; night, progress notes 3.4.4).

```powershell
.\bdd-tool C:\gh\cand_11_Dec\judges features
```

#### latex-decode

Cucumber-Ruby. Repository: inukshuk/latex-decode. Features in `features`.

Baseline: 49 scenarios, 49 pass alone with the same result in all 3 runs.
Whole project: 1.1 h; 49 of 49 scenarios analysed, 0 of 65 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\latex-decode features
```

#### lopata

Cucumber-Ruby. Repository: avolochnev/lopata. Features in `features`.

Baseline: 53 scenarios, 51 pass alone with the same result in all 3 runs.
Whole project: 1.8 h; 50 of 53 scenarios analysed, 2 of 123 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\lopata features
```

#### modulesync

Cucumber-Ruby. Repository: voxpupuli/modulesync. Features in `features`.

Baseline: 75 scenarios, 72 pass alone with the same result in all 3 runs.
Whole project: 6.7 h; 64 of 75 scenarios analysed, 75 of 295 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\modulesync features
```

#### namae

Cucumber-Ruby. Repository: berkmancenter/namae. Features in `features`.

Baseline: 33 scenarios, 30 pass alone with the same result in all 3 runs.
Whole project: 1.1 h; 30 of 33 scenarios analysed, 10 of 51 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\namae features
```

#### odm_sl

Cucumber-Ruby. Repository: brucetesar/odm_sl. Features in `features`.

Baseline: 29 scenarios, 29 pass alone with the same result in all 3 runs.
Whole project: 42 min; 27 of 29 scenarios analysed, 2 of 41 steps redundant alone.

Its steps call the project's own .bat programs in `bin`, so `bin` goes first on PATH.

Settings first (in the same window):

```powershell
$env:PATH = "C:\gh\cand_11_Dec\odm_sl\bin;" + $env:PATH
```

```powershell
.\bdd-tool C:\gh\cand_11_Dec\odm_sl features
```

Afterwards: close the window (PATH).

#### sugar_utils

Cucumber-Ruby. Repository: sugarcrm/sugar_utils. Features in `features`.

Baseline: 33 scenarios, 18 pass alone with the same result in all 3 runs.
Whole project: 43 min; 18 of 33 scenarios analysed, 6 of 25 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\sugar_utils features
```

#### table_print

Cucumber-Ruby. Repository: arches/table_print. Features in `features`.

Baseline: 36 scenarios, 33 pass alone with the same result in all 3 runs.
Whole project: 2.4 h; 33 of 36 scenarios analysed, 10 of 149 steps redundant alone.

```powershell
.\bdd-tool C:\gh\cand_11_Dec\table_print features
```
