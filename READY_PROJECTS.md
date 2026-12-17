# Projects ready for bdd-tool.py

Every project below was checked: bdd-tool.py ran on it (on the whole project or on one small feature file) and
analysed its scenarios. The commands start the tool on the whole feature folder; put a single feature file instead
of the folder to test only that file.

Then go to the tool folder: `cd C:\Users\PC\Desktop\bdd-tool-current`.

| Framework | Ready (earlier searches) | Ready (deeper search) | Not ready |
|---|---|---|---|
| Behave | 21 | 6 | 1 (behave-django: its features run only through Django's `manage.py behave`) |
| Cucumber.js | 12 | 4 | 0 |
| Cucumber-JVM | 15 | 13 | 1 (bdd-for-all: needs a WireMock server that its JUnit runner starts; see C:\gh\night_6_Dec\README.md) |
| Cucumber-Ruby | 25 | 13 | 4 that do not run on Windows (C:\gh\rb\README.md) |
| **Total for bdd-tool.py** | **73** (16 of them added later, marked "(added later)"; 3 `--glue` projects, marked "(with --glue)") | **36** (section "New projects from the deeper search" at the end) | out of the earlier searches: see README.txt in `C:\gh\cand_4_Dec` and `C:\gh\cand_4_Dec_b`; out of the deeper search: `C:\gh\cand_11_Dec\README.md` |

Together 109 ready projects. Left out of the runs on purpose: **app** (it sends real requests to
api.github.com when a Given is hidden) and **bdd-for-all** (above). Now the tool runs as one process per
project (`bdd-tool-parallel` and its parts were removed); "with 3 parts" below means a run of that older version.

## Behave

Command: `.\bdd-tool FOLDER FEATURES --runner RUNNER` (the runner is the project's own Python).

| Project | Kind | Folder | Features | Runner | Set first | Feature files | Files the tool cannot use | Small check |
|---|---|---|---|---|---|---|---|---|
| snap | application: US food-aid benefits API | `Projects_for_later\snap` | `features` | `C:\gh\venv_app_snap\Scripts\python.exe` |  | 5 |  | whole project (reports\snap.txt): 612 steps, 73 redundant |
| loveletter | application: card game (FastAPI) | `Projects_for_later\loveletter` | `features` | `C:\gh\venv_app_loveletter\Scripts\python.exe` |  | 8 |  | princess.feature: 5 steps, 0 redundant |
| parcoursup | application: university admission algorithms | `Projects_for_later\parcoursup` | `tests` | `C:\gh\venv_app_parcoursup\Scripts\python.exe` |  | 5 |  | ordreappel-4-1.feature: 6 steps, 1 redundant |
| mqtt-io | application: IoT service (GPIO to MQTT) | `Projects_for_later\mqtt-io` | `mqtt_io\tests\features` | `C:\gh\venv_app_mqtt-io\Scripts\python.exe` |  | 8 |  | server_init_sensor.feature: 6 steps, 1 redundant |
| onetime | application: one-time secret service | `Projects_for_later\onetime` | `tests\behave_tests` | `C:\gh\venv_app_onetime\Scripts\python.exe` |  | 3 |  | secret_manager.feature: 6 steps, 0 redundant |
| todone | application: to-do list CLI | `Projects_for_later\todone` | `todone\tests\features` | `C:\gh\venv_app_todone\Scripts\python.exe` |  | 5 |  | new.feature: 8 steps, 0 redundant |
| quizzer | application: quiz web app | `Projects_for_later\quizzer` | `features` | `C:\gh\venv_app_quizzer\Scripts\python.exe` |  | 7 |  | StudentInitiatesQuiz.feature: 3 steps, 0 redundant |
| atmosphere | application: cloud CLI with a mock server | `Projects_for_later\atmosphere` | `features` | `C:\gh\venv_app_atmosphere\Scripts\python.exe` | `$env:PATH = "C:\gh\venv_app_atmosphere\Scripts;" + $env:PATH` | 12 |  | cmdline.allocation_source.feature: 4 steps, 2 redundant |
| connect4 | application: terminal game | `Projects_for_later\connect4\Implementation` | `features` | `C:\gh\venv_app_connect4\Scripts\python.exe` |  | 1 |  | connect_four.feature: 17 steps, 1 redundant |
| jbom | application: KiCad bill-of-materials CLI | `Projects_for_later\jbom` | `features` | `C:\gh\venv_app_jbom\Scripts\python.exe` | `$env:PATH = "C:\gh\venv_app_jbom\Scripts;" + $env:PATH; $env:PYTHONUSERBASE = "C:\gh\jb_userbase"` | 59 |  | console_output.feature: 3 steps, 1 redundant |
| automate-home | application: home automation | `Projects_for_later\automate-home` | `home\features` | `C:\gh\venv_ah\Scripts\python.exe` |  | 15 |  | whole project (reports\automate-home.txt): 792 steps, 185 redundant |
| pyadr | application: architecture decision records CLI | `Projects_for_later\pyadr` | `features` | `C:\gh\venv_pyadr\Scripts\python.exe` | `$env:PATH = "C:\gh\venv_pyadr\Scripts;" + $env:PATH` | 21 |  | verifications_before_processing_proposed_adr.feature: 3 steps, 2 redundant |
| python-docx | library: Word files | `Projects_for_later\python-docx` | `features` | `C:\gh\venv_docx\Scripts\python.exe` |  | 67 |  | blk-add-paragraph.feature: 5 steps, 0 redundant |
| pyArchimate | library: ArchiMate models | `Projects_for_later\pyArchimate` | `tests\features` | `C:\gh\venv_archimate\Scripts\python.exe` |  | 20 |  | integration.feature: 8 steps, 0 redundant |
| cel-python | library: CEL interpreter | `Projects_for_later\cel-python` | `features` | `C:\gh\venv_cel\Scripts\python.exe` |  | 34 | **14 unreadable** (the tool skips them and names them in the report) | plumbing.feature: 7 steps, 2 redundant |
| quantarhei | library: quantum physics | `Projects_for_later\quantarhei` | `tests\behave\features` | `C:\gh\venv_quantarhei\Scripts\python.exe` |  | 11 |  | superoperator.feature: 5 steps, 0 redundant |
| behave-asl | BDD tool | `Projects_for_later\behave-asl` | `features` | `C:\gh\venv_ba\Scripts\python.exe` |  | 92 |  | format_with_lookups.feature: 3 steps, 0 redundant |
| behave | BDD tool (Behave's own suite) | `Projects_for_later\behave` | `features` | `C:\gh\venv_behave_self\Scripts\python.exe` | `$env:PATH = "C:\gh\venv_behave_self\Scripts;" + $env:PATH` | 98 | **4 unreadable** (the tool skips them and names them in the report); 1 not English (skipped); 23 with Rule: (skipped). With `--mutation` the tool before the cut crashed here: Behave's own code is the product, and a mutant in Behave's JSON report writer made a report the tool cannot read. Since the cut the tool makes no mutants for Behave, so this cannot happen any more | feature.exclude_from_run.feature: 6 steps, 1 redundant |
| behave-restful | BDD tool | `Projects_for_later\behave-restful` | `features` | `C:\gh\venv_br\Scripts\python.exe` |  | 23 |  | request_headers.feature: 1 steps, 0 redundant |
| behave-pandas | BDD tool | `Projects_for_later\behave-pandas` | `features` | `C:\gh\venv_bp\Scripts\python.exe` |  | 6 |  | nullable_dtypes.feature: 6 steps, 0 redundant |
| behavex (added later) | BDD tool: Behave wrapper (parallel runs, reports) | `C:\gh\cand_4_Dec\behavex` | `tests\features` (only the 35 files directly in it, one file at a time: the sub folders are test data that its steps run) | `C:\gh\cand_4_Dec\behavex\.venv\Scripts\python.exe` | `$env:PATH = "C:\gh\cand_4_Dec\behavex\.venv\Scripts;" + $env:PATH` | 35 | | baseline: 204 scenarios, 199 pass alone |

## Cucumber.js

Command: `.\bdd-tool FOLDER FEATURES` (Node is found by itself; the packages are in each project's `node_modules`).

| Project | Kind | Folder | Features | Set first | Feature files | Files the tool cannot use | Small check |
|---|---|---|---|---|---|---|---|
| Pharaoh-js | application: strategy game | `Projects_for_later\Pharaoh-js` | `features` |  | 15 |  | whole project (reports\Pharaoh-js.txt): 1073 steps, 299 redundant |
| buddy | application: desktop assistant | `Projects_for_later\buddy` | `specs` | `$env:NODE_OPTIONS = "--import tsx"` | 73 |  | grouping-candidates.feature: 3 steps, 0 redundant |
| HowDone | application: task-tracking CLI | `Projects_for_later\HowDone` | `test\bdd\features` | `$env:NODE_OPTIONS = "--conditions=source"; $env:HOWDONE_BDD_RUNTIME = "source"` | 14 |  | diagnostics.feature: 8 steps, 0 redundant |
| Gherklin | BDD tool: Gherkin linter | `Projects_for_later\Gherklin` | `tests\acceptance\features` | `$env:NODE_OPTIONS = "--import tsx/esm"` | 31 |  | no-dupe-features.feature: 3 steps, 0 redundant |
| veggies | BDD tool: step library | `Projects_for_later\veggies` | `tests\functional\features` |  | 10 |  | state.feature: 4 steps, 4 redundant |
| finitio.js | library: data validation language | `C:\gh\js\finitio.js` | `features` |  | 66 |  | dressing/tuple-type-with-typed-extra.feature: 4 steps, 0 redundant |
| wizard | application: Amplitude setup wizard CLI | `C:\gh\js\wizard` | `features` |  | 11 |  | 08-outro.feature: 4 steps, 0 redundant |
| security-action | application: Brave security GitHub Action | `C:\gh\js\security-action` | `features` |  | 39 |  | pull_request_changed_files.feature: 12 steps, 4 redundant |
| scrybble | application: Obsidian plugin | `C:\gh\js\scrybble` | `features` |  | 3 |  | navigation.feature: 10 steps, 4 redundant |
| quick-translate | application: translation app (small) | `C:\gh\js\quick-translate` | `features` |  | 1 |  | target_import.feature: 12 steps, 2 redundant |
| cucumber-js-tsflow (added later) | BDD tool: TypeScript bindings for Cucumber.js | `C:\gh\cand_4_Dec\cucumber-js-tsflow` | `cucumber-tsflow-specs\features` | run it ALONE, with nothing else busy on the laptop: its steps start a nested Cucumber run that must end within Cucumber.js's 5 s step limit (with 3 parts at once 7 of 52 passed; alone 48 of 52 passed; in the run of the 73 older projects, 44 of 52 failed even alone) | 7 | | baseline: 52 scenarios, 50 pass alone |
| ridrs.app (added later) | application: indoor cycling platform | `C:\gh\cand_4_Dec\ridrs.app` | `tests\features` | `$env:NODE_OPTIONS = "--import tsx"` | 226 | 755 scenarios tagged @ui are left out (the project runs them with its second profile "ui"; the tool uses the default profile) | baseline: 1574 scenarios, 811 pass alone |

## Cucumber-JVM

First, in the same window: `$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"` (all Java packages are there,
so Maven works offline). Command: `.\bdd-tool FOLDER FEATURES`. Most feature folders are not `src\test\resources`.

| Project | Kind | Folder | Features | Set first | Feature files | Files the tool cannot use | Small check |
|---|---|---|---|---|---|---|---|
| epubcheck | application: EPUB validator (W3C) | `Projects_for_later\epubcheck` | `src\test\resources` |  | 50 | 8 with Rule: (skipped) | previews-package-document.feature: 3 steps, 2 redundant |
| liquibase-linter-core | tool: Liquibase linter | `C:\gh\jvm\liquibase-linter\liquibase-linter-core` | `src\test\features` |  | 36 | 4 with Rule: (skipped) | rule-condition-matches-context.feature (reports): 18 steps, 3 redundant |
| eforms-sdk-analyzer | application: EU eForms SDK analyzer | `C:\gh\jvm\eforms-sdk-analyzer` | `src\test\resources\eu\europa\ted\eforms\sdk\analysis\cucumber` |  | 68 |  | tedefo-2206.feature: 4 steps, 0 redundant |
| java-sdk | library: OpenFeature SDK | `C:\gh\jvm\java-sdk` | `spec\specification\assets\gherkin` |  | 5 |  | hooks.feature: 12 steps, 0 redundant |
| markdown-to-asciidoc | library: Markdown to AsciiDoc | `C:\gh\jvm\markdown-to-asciidoc` | `src\test\resources` |  | 9 |  | paragraphs.feature: 8 steps, 0 redundant |
| 02160_roborally | application: RoboRally game (student project) | `C:\gh\jvm\02160_roborally` | `src\test\resources\featureFiles` |  | 3 |  | Interaction.feature: 10 steps, 3 redundant |
| ProjektStyring02161 | application: project planning (student project) | `C:\gh\jvm\ProjektStyring02161` | `features` |  | 17 |  | Projekt/omdoeb_Projekt.feature: 21 steps, 4 redundant |
| 02161-Exam-Project | application: project planning (student project) | `C:\gh\jvm\02161-Exam-Project` | `features` |  | 15 |  | getRegisteredTime.feature: 10 steps, 1 redundant |
| 02161-Software-Engineering-Project | application: project management (student project) | `C:\gh\jvm\02161-Software-Engineering-Project` | `features` |  | 31 |  | assign_project_leader.feature: 3 steps, 2 redundant |
| arcadedb-engine | application: ArcadeDB graph database (openCypher TCK, 3,897 scenario runs) | `C:\gh\jvm\arcadedb\engine` | `src\test\resources\opencypher\tck\features` | `$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo -Dmaven.buildNumber.skip=true"` (the copy has no .git); Maven compiles the copy in about 3.5 min | 220 |  | clauses/merge/Merge8.feature and return-orderby/ReturnOrderBy3.feature: 6 steps, 0 redundant |
| cucumber-jutils (added later) | BDD tool: Cucumber utilities for Java | `C:\gh\cand_4_Dec\cucumber-jutils` | `src\test\resources\features` | add `--glue com.cucumber.utils` to the command | 17 | | baseline: 98 scenarios, 96 pass alone |
| flight-booking-clean-architecture (with --glue) | application: flight booking (Spring Boot) | `C:\gh\jvm\flight-booking-clean-architecture` | `src\test\resources\features` | add `--glue org.pt.flightbooking` to the command | 3 | 1 scenario calls the outside Skypicker service (left out) | whole project (reports\flight-booking-clean-architecture.txt): 13 steps, 10 redundant |
| java-algorand-sdk (with --glue) | library: Algorand SDK | `C:\gh\jvm\java-algorand-sdk` | `src\test\resources\com\algorand\algosdk\unit` (unit features only; the integration features need an Algorand node) | add `--glue com.algorand.algosdk.unit --glue com.algorand.algosdk.cucumber.shared` to the command | 16 | 17 scenarios have tags that are not in the project's own `src\test\unit.tags` (undefined steps, left out) | whole project (reports\java-algorand-sdk.txt): 322 steps, 73 redundant |
| up-java (with --glue) | library: Eclipse uProtocol | `C:\gh\jvm\up-java` | `up-spec\basics\FILE.feature`, one file at a time | the uuid files with `--glue org.eclipse.uprotocol.uuid`, the uuri files with `--glue org.eclipse.uprotocol.uri` (the two share a step text) | 5 | | whole project, 5 files joined (reports\up-java.txt): 22 steps, 2 redundant |
| cucable example-project (added later) | BDD tool: example project of the Cucable Maven plugin | `C:\gh\cand_4_Dec_b\cucable-plugin\example-project` | `src\test\resources\features` | add `--glue steps` to the command | 19 | **DOUBTFUL: all step methods are empty** (a demo for the plugin), so every step is "redundant" (night run: 36 of 36). Probably drop it (demo rule) | baseline: 28 scenarios, 28 pass alone |

## Cucumber-Ruby

Command: `.\bdd-tool FOLDER FEATURES` (Ruby is found by itself in `C:\gh\tools\ruby34\bin`; the gems are in each
project's `vendor\bundle`). The monorepos (middleman, rspec) need two settings first, and
`Remove-Item Env:BUNDLE_GEMFILE, Env:BUNDLE_PATH` afterwards, before another project.

| Project | Kind | Folder | Features | Set first | Feature files | Files the tool cannot use | Small check |
|---|---|---|---|---|---|---|---|
| citeproc | library: citation processor | `C:\gh\rb\citeproc` | `features` |  | 802 |  | InterveningEmpty.feature: 3 steps, 0 redundant |
| jekyll-scholar | plugin for Jekyll | `C:\gh\rb\jekyll-scholar` | `features` | run it with nothing else at the same time, or give it its own TEMP folder: its tests delete and make again one fixed folder, `%TEMP%\jekyll` | 21 |  | removeduplicate.feature: 15 steps, 3 redundant |
| carrierwave | library: file uploads | `C:\gh\rb\carrierwave` | `features` |  | 12 |  | file_storage.feature: 16 steps, 0 redundant |
| hiera-eyaml | application: encrypted config | `C:\gh\rb\hiera-eyaml` | `features` |  | 12 |  | config.feature: 5 steps, 0 redundant |
| reek | application: code smell detector | `C:\gh\rb\reek` | `features` |  | 29 |  | configuration_files/mix_accept_reject_setting.feature: 9 steps, 0 redundant |
| middleman-core | application: static site generator | `C:\gh\rb\middleman\middleman-core` | `features` | `$env:BUNDLE_GEMFILE = "C:\gh\rb\middleman\Gemfile"; $env:BUNDLE_PATH = "C:\gh\rb\middleman\vendor\bundle"` (remove both afterwards) | 97 |  | automatic_alt_tags.feature: 3 steps, 0 redundant |
| stoplight | library: circuit breaker | `C:\gh\rb2\stoplight` | `features` |  | 20 | 5 with Rule: (skipped); 87 of 118 scenarios need a Redis server (left out; 55 of them the project's own profile keeps out as well) | telemetry.feature: 3 steps, 0 redundant |
| rspec-expectations | library | `C:\gh\rb2\rspec\rspec-expectations` | `features` | `$env:BUNDLE_GEMFILE = "C:\gh\rb2\rspec\Gemfile"; $env:BUNDLE_PATH = "C:\gh\rb2\rspec\vendor\bundle"` (remove both afterwards) | 36 |  | all.feature: 4 steps, 0 redundant |
| rspec-mocks | library | `C:\gh\rb2\rspec\rspec-mocks` | `features` | `$env:BUNDLE_GEMFILE = "C:\gh\rb2\rspec\Gemfile"; $env:BUNDLE_PATH = "C:\gh\rb2\rspec\vendor\bundle"` (remove both afterwards) | 32 |  | any_test_framework.feature: 3 steps, 0 redundant |
| rspec-core | library | `C:\gh\rb2\rspec\rspec-core` | `features` | `$env:BUNDLE_GEMFILE = "C:\gh\rb2\rspec\Gemfile"; $env:BUNDLE_PATH = "C:\gh\rb2\rspec\vendor\bundle"` (remove both afterwards) | 72 |  | require_option.feature: 3 steps, 0 redundant |
| cucumber-ruby | BDD tool | `C:\gh\rb\cucumber-ruby` | `features` |  | 86 | 1 not English (skipped); 2 with Rule: (skipped) | finding_steps.feature: 3 steps, 0 redundant |
| cuke_modeler | BDD tool | `C:\gh\rb\cuke_modeler` | `testing\cucumber\features` |  | 34 |  | step_comparison.feature: 4 steps, 3 redundant |
| cql | BDD tool | `C:\gh\rb\cql` | `testing\cucumber\features` |  | 9 |  | dsl.feature: 3 steps, 1 redundant |
| cuke_linter | BDD tool | `C:\gh\rb\cuke_linter` | `testing\cucumber\features` |  | 33 |  | locally_scoping_linters.feature: 3 steps, 1 redundant |
| jekyll (added later, Islam's list) | application: static site generator | `C:\gh\cand_4_Dec_b\jekyll` | `features` | | 28 | | baseline: 289 scenarios, 289 pass alone |
| asciidoctor (added later, Islam's list) | application: AsciiDoc processor | `C:\gh\cand_4_Dec_b\asciidoctor` | `features` | | 4 | | baseline: 59 scenarios, 59 pass alone |
| pio (added later) | library: network packet parser (Trema) | `C:\gh\cand_4_Dec_b\pio` | `features` | | 87 | | baseline: 275 scenarios, 270 pass alone |
| uk_account_validator (added later) | library: UK bank account check | `C:\gh\cand_4_Dec_b\uk_account_validator` | `features` | | 8 | | baseline: 20 scenarios, 20 pass alone |
| ftpd (added later) | library: FTP server | `C:\gh\cand_4_Dec\ftpd` | `features\ftp_server` | | 51 | | baseline: 270 scenarios, 155 pass alone |
| bibtex-ruby (added later) | library: BibTeX | `C:\gh\cand_4_Dec\bibtex-ruby` | `features` | | 22 | | baseline: 33 scenarios, 33 pass alone |
| edtf-ruby (added later) | library: EDTF dates | `C:\gh\cand_4_Dec\edtf-ruby` | `features` | | 13 | | baseline: 35 scenarios, 35 pass alone |
| gimme (added later) | library: test doubles | `C:\gh\cand_4_Dec\gimme` | `features` | | 14 | | baseline: 27 scenarios, 24 pass alone |
| cuke_cataloger (added later) | BDD tool | `C:\gh\cand_4_Dec\cuke_cataloger` | `testing\cucumber\features` | | 8 | | baseline: 50 scenarios, 50 pass alone |
| Macros4Cuke (added later) | BDD tool: macro steps | `C:\gh\cand_4_Dec\Macros4Cuke` | `features` | | 8 | | baseline: 19 scenarios, 9 pass alone |
| active_cucumber (added later) | BDD tool: ActiveRecord steps | `C:\gh\cand_4_Dec\active_cucumber` | `features` | | 10 | | baseline: 36 scenarios, 36 pass alone |

## New projects from the deeper search (36 projects)

From the deeper search (`C:\Users\PC\Desktop\BDD\Project_search_11_Dec`, ranking.md; made with AI help). Every
project is in `C:\gh\cand_11_Dec\NAME`; the list with the reasons for the 249 that are out is
`C:\gh\cand_11_Dec\README.md`. READY means: at least 10 scenarios pass alone with the same result in all 3 baseline
runs. The commands are in COMMANDS.md, section "New projects from the deeper search".

Settings first, for every project of this section: `$env:PYTHONUTF8 = "1"`, and

- Behave: `$env:PATH = "C:\gh\cand_11_Dec\NAME\.venv\Scripts;" + $env:PATH`. The runner is found by itself (the
  project's `.venv`), so `--runner` is not needed.
- Cucumber-JVM: `$env:MAVEN_OPTS = "-Dmaven.repo.local=C:/gh/tools/m2repo"`.
- Cucumber-Ruby: the gems are in one shared folder, and Ruby 3.4 needs some former default gems on RUBYLIB (nothing
  is downloaded, the projects are not changed): `$env:BUNDLE_PATH = "C:\gh\cand_11_Dec\_gems"`,
  `$env:BUNDLER_VERSION = "2.6.9"` and RUBYLIB (the full line is in COMMANDS.md). Remove the three afterwards
  (`Remove-Item Env:BUNDLE_PATH, Env:BUNDLER_VERSION, Env:RUBYLIB`), or the older Ruby projects do not find their
  own gems.

"Whole project" is the run with the final tool and `--mutation` (`C:\gh\night_14_Dec`, 5 projects at
a time); app is from the full check (`C:\gh\night_12_Dec`, tool with 3 parts).

| Project | Framework | Repository | Features | Set first / extra arguments | Baseline (scenarios, pass alone 3 of 3, flaky) | Whole project |
|---|---|---|---|---|---|---|
| DCOP-Decentralised-Control-of-Intelligent-Devices | Behave | muglyon/DCOP-Decentralised-Control-of-Intelligent-Devices | `app\features` | `$env:PYTHONPATH = "C:\gh\cand_11_Dec\DCOP-Decentralised-Control-of-Intelligent-Devices\app"` (its environment.py imports modules from app) | 31, 30, 1 | 31 of 31 analysed, 12 of 67 steps redundant alone. Some verdicts depend on chance (rooms get random devices, no seed) |
| endless-python-sdk | Behave | sabma-labs/endless-python-sdk | `features` |  | 34, 34, 0 | 34 of 34, 2 of 68 |
| obsidian-to-notion | Behave | JimBarrows/obsidian-to-notion | `tests\integration\features` |  | 82, 37, 1 (44 do not pass alone) | 38 of 82, 6 of 126 |
| python-pptx | Behave | scanny/python-pptx | `features` |  | 371, 371, 0 | 371 of 371, 12 of 553 |
| terminalDrawerPython | Behave | benno0810/terminalDrawerPython | `features` |  | 20, 20, 0 | 20 of 20, 4 of 75 |
| valid8r | Behave | mikelane/valid8r | `tests\bdd\features` |  | 452, 433, 2 | 435 of 452, 560 of 1,472 (mostly "... is available" Givens) |
| app | Cucumber.js | repository-settings/app | `test\integration\features` | **LEFT OUT of the runs**: when a Given that registers a mock handler is hidden, it sends real requests to api.github.com | 55, 52, 0 | full check: 52 of 55, 10 of 137 |
| github-actions-node-ci | Cucumber.js | form8ion/github-actions-node-ci | `test\integration\features` | | 25, 25, 0 | 15 of 25, 9 of 46 (25 of 25 analysed; with 5 projects at once, 10 baseline runs took longer than 60 s; `--timeout 180` may bring them back) |
| javascript | Cucumber.js | form8ion/javascript | `test\integration\features` | run it alone: many steps are close to Cucumber.js's 5 s step limit | 79, 36, 0 | 34 of 79, 70 of 207 (10.8 h) |
| project | Cucumber.js | form8ion/project | `test\integration\features` |  | 24, 19, 0 | 13 of 24, 15 of 52 |
| acousticrules | Cucumber-JVM | Framstag/acousticrules | `src\test\resources\com\framstag\acousticrules` |  | 44, 44, 0 | 44 of 44, 10 of 94 |
| back-end-framework | Cucumber-JVM | NTTData-QA/back-end-framework | `src\test\resources\features` | Spring Boot on a fixed port: never two runs of it (or of e-lesson) at the same time | 24, 24, 0 | 24 of 24, 18 of 74 |
| e-lesson | Cucumber-JVM | krzykrucz/e-lesson | `src\test\resources\com\krzykrucz\elesson\currentlesson\domain` | `--glue com.krzykrucz.elesson.currentlesson.domain` (the step code is Kotlin) | 23, 23, 0 | 23 of 23, 8 of 94 |
| EventPlanner | Cucumber-JVM | elJalieh/EventPlanner | `MyFeatures` |  | 35, 35, 0 | 35 of 35, 53 of 78 |
| finalfit | Cucumber-JVM | raswafafit/finalfit | `src\feature` |  | 41, 37, 4 | 37 of 41, 68 of 119 |
| generic-webhook-trigger-plugin | Cucumber-JVM | jenkinsci/generic-webhook-trigger-plugin | `src\test\resources\org\jenkinsci\plugins\gwt\bdd` |  | 32, 32, 0 | 32 of 32, 21 of 160 |
| New_Car_acce | Cucumber-JVM | MaiOrgan/New_Car_acce | `src\test\resources\features` |  | 26, 26, 0 | 26 of 26, 44 of 65 |
| PokeRally | Cucumber-JVM | ninerkuni/PokeRally | `src\test\resources\featureFiles` |  | 43, 43, 0 | 43 of 43, 82 of 238 |
| request-validator | Cucumber-JVM | SeunMatt/request-validator | `src\test\resources\features` |  | 34, 34, 0 | 34 of 34, 68 of 122 |
| SW-Project | Cucumber-JVM | SWProjectForFitnessProgram/SW-Project | `src\test\java\Features` |  | 54, 51, 0 | 51 of 54, 88 of 135 |
| Sweet_Management | Cucumber-JVM | NewSweetOrg/Sweet_Management | `Features` |  | 28, 27, 0 | 27 of 28, 34 of 67 |
| Sweet_mgt_sys | Cucumber-JVM | sweet18-8-2024/Sweet_mgt_sys | `cases` |  | 45, 43, 2 | 43 of 45, 54 of 67 |
| tennis-cucumber | Cucumber-JVM | paschyz/tennis-cucumber | `src\test\resources\hellocucumber\features` |  | 27, 27, 0 | 27 of 27, 26 of 94 |
| citeproc-ruby | Cucumber-Ruby | inukshuk/citeproc-ruby | `features` |  | 32, 25, 0 | 25 of 32, 3 of 56 |
| config-me | Cucumber-Ruby | cheef/config-me | `features` |  | 22, 21, 0 | 21 of 22, 20 of 55 |
| contracts.ruby | Cucumber-Ruby | egonSchiele/contracts.ruby | `features` |  | 88, 86, 0 | 86 of 88, 22 of 262 |
| dozuki | Cucumber-Ruby | jamesalmond/dozuki | `features` |  | 32, 31, 0 | 31 of 32, 0 of 62 |
| finitio-rb | Cucumber-Ruby | enspirit/finitio-rb | `features\finitio` |  | 150, 150, 0 | 150 of 150, 27 of 281 |
| judges | Cucumber-Ruby | yegor256/judges | `features` | | 54, 54, 0 | 52 of 54, 25 of 64. Some verdicts depend on files left in the project copy by earlier checks |
| latex-decode | Cucumber-Ruby | inukshuk/latex-decode | `features` |  | 49, 49, 0 | 49 of 49, 0 of 65 |
| lopata | Cucumber-Ruby | avolochnev/lopata | `features` |  | 53, 51, 0 | 50 of 53, 2 of 123 |
| modulesync | Cucumber-Ruby | voxpupuli/modulesync | `features` |  | 75, 72, 1 | 64 of 75, 75 of 295 (6.7 h) |
| namae | Cucumber-Ruby | berkmancenter/namae | `features` |  | 33, 30, 0 | 30 of 33, 10 of 51 |
| odm_sl | Cucumber-Ruby | brucetesar/odm_sl | `features` | `$env:PATH = "C:\gh\cand_11_Dec\odm_sl\bin;" + $env:PATH` (its steps call the project's own .bat programs) | 29, 29, 0 | 27 of 29, 2 of 41 |
| sugar_utils | Cucumber-Ruby | sugarcrm/sugar_utils | `features` |  | 33, 18, 0 | 18 of 33, 6 of 25 |
| table_print | Cucumber-Ruby | arches/table_print | `features` |  | 36, 33, 0 | 33 of 36, 10 of 149 |

## What was done to make them ready

- New Python environments for pyadr, cel-python, quantarhei and Behave's own suite (`C:\gh\venv_pyadr`, `venv_cel`,
  `venv_quantarhei`, `venv_behave_self`; editable installs of the copies in Projects_for_later). cel-python also needed `packaging`.
- HowDone: the two npm workspace links in `node_modules` (`howdone`, `howdone-cli`) were missing in the copy; recreated
  as junctions to its own `packages\core` and `packages\cli`.
- HowDone, Gherklin, veggies: a small `cucumber.cjs` / `cucumber.mjs` was added in the project folder (with a comment),
  because these projects start Cucumber with their own script and bdd-tool.py only reads a config in the project folder.
- epubcheck: maven-dependency-plugin 3.0.2 was downloaded once into `C:\gh\tools\m2repo` (25 small files).
- New projects in `C:\gh\js` and `C:\gh\jvm`: see the README.md in each folder (installs, builds, dropped candidates).
- Projects marked "(added later)": the two candidate batches (`C:\gh\cand_4_Dec`, `C:\gh\cand_4_Dec_b`; made with
  AI help). Each was run once on every scenario (`--baseline-only`); the "baseline" column gives that result. Changes,
  out projects and reasons: README.txt in each batch folder. Changed for Ruby 3.4: pio (cucumber.yml `--tags 'not @wip'`,
  Gemfile.lock moved to .orig), asciidoctor (nokogiri `'>= 1.15.0'` in the gemspec); the originals are kept as `.orig`.
- Islam's activity rules (at least 6 commits, 2 people, 1 star or fork): see
  `C:\Users\PC\Desktop\BDD\Activity_rules_4_Dec\activity.md`. Fail: todone, Pharaoh-js, HowDone, 02161-Exam-Project,
  Macros4Cuke, ridrs.app. The 4 DTU student projects stay in for now (my decision).
- New projects: set-up notes in `C:\gh\cand_11_Dec\README.md` (DCOP PYTHONPATH, odm_sl bin on PATH, e-lesson
  `--glue`, the shared gem folder `_gems`, the RUBYLIB line for Ruby 3.4). The projects themselves are not changed.
- coverage.py 7.18.0 (needed for `--coverage` with Behave) was copied, not downloaded, from the
  python-pptx `.venv` into the Python environments that did not have it: endless-python-sdk and
  terminalDrawerPython; venv_app_snap, loveletter, parcoursup, mqtt-io, todone, quizzer, atmosphere,
  connect4, jbom, venv_pyadr, venv_cel, venv_behave_self and behavex's `.venv`. All are Python 3.11.9.

## Known limits

- Files the Gherkin parser cannot read are not tested (cel-python 14, behave 4, and 1 behave file without a Feature).
  The tool skips them and names them in the report.
- Scenarios in `Rule:` blocks are counted since the earlier tool (the "with Rule: (skipped)" notes above are from the
  checks before that). Behave 1.4.0.dev0 gives no status to a scenario in a `Rule:` that is not the last of its file,
  so the tool leaves it out (behave: 106 scenarios; progress notes, section 4).
- Two runs at the same time share the system temp folder: a project whose tests use one fixed folder there
  (jekyll-scholar, `%TEMP%\jekyll`) must run alone or with its own TEMP folder. (`bdd-tool-parallel` and its parts were
  removed.)
- Failing or flaky scenarios are left out by the tool (it says so in the report).
- Slow projects (about 10 s per run): scrybble, roborally, all Ruby projects. A whole project can take hours. `--mutation`
  adds runs (4 real projects: 10% to 53% more), and Java takes longer still because every mutant is compiled.
- The tool makes ONE copy of the project per run, and all checks use it. If hiding a step lets a scenario depend on
  files that earlier checks left in the copy (judges), or on chance (DCOP), a step can look redundant in one run and
  not in another (night run: 12 of 5,599 verdicts differed from the full check; progress notes 3.4.4).
- Cucumber.js stops a step after 5 s. Projects whose steps start a nested Cucumber or other slow programs
  (cucumber-js-tsflow, javascript) lose scenarios when the laptop is busy.
- Projects that need a server their own test setup starts, which the tool does not start: stoplight (Redis),
  bdd-for-all (WireMock, not run).
- app sends real requests to api.github.com when a Given is hidden, so it is left out of the runs.
- Now (my decision: coverage for Java and Python, mutation for Java) `--coverage` works only for Behave and
  Cucumber-JVM, and `--mutation` only for Cucumber-JVM; for the other frameworks the tool runs without them and says
  so in the report. The runs (`C:\gh\night_14_Dec`, `C:\gh\night_15_Dec`) used the tool before this
  cut, so their reports also have coverage for Cucumber.js and Cucumber-Ruby and mutants for all four frameworks.

