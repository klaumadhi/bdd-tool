# Results

The reports of the tool on the 4 demo shops and on the real projects I tested. Every analysed project has two to
four files:

| File | What is in it |
|---|---|
| `NAME.txt` | the report: every Given/When step with its verdict and, for a needed step, what broke without it; the steps that can be removed together; the cost of each phase |
| `NAME.csv` | the coding sheet: one row per Given/When step (columns below) |
| `NAME_coverage.csv` | with `--coverage`: the product lines that run only because of a redundant step, or of the group |
| `NAME_mutants.csv` | with `--mutation`: the mutants, and which of them the scenario finds with and without the step |

A project that was tested one feature file at a time has one set of files per feature file (`PROJECT_FILE.txt`).
The paths in the reports are the folders on my laptop.

## Folders

| Folder | What | Projects |
|---|---|---|
| `demo_shops/` | the 4 demo shops, with the tool in 3 files and `--mutation`; `weak_checks` is weak_checks.feature alone | 4 |
| `new_projects/` | the projects from the deeper search of GitHub repositories, final tool with `--mutation` | 35 |
| `older_projects/` | the older ready projects, final tool with `--mutation`; this run is still going | 53 of 73 till now |

Check a demo shop against its planted answers:

```powershell
python check_demo_shop.py results/demo_shops/demo_shop.csv      # 98 right, 0 wrong, 3 known limit, 1 missing
```

## How the numbers were made

- Every scenario runs alone. It first runs 3 times unchanged and must pass every time; otherwise it is left out
  (flaky, or it does not pass alone), and the `.txt` report says why.
- Then each Given/When step is hidden on its own. Same result: the step is redundant alone. Otherwise the report
  says what broke.
- The group search finds the largest set of steps that can be removed together: every set for up to 4 Given/When
  steps, ddmin plus a pair check for more.
- The real projects ran with the tool before coverage was limited to Behave and Cucumber-JVM and mutation to
  Cucumber-JVM, so their sheets also have coverage and mutants for Cucumber.js and Cucumber-Ruby. The verdicts are
  found the same way by the current tool: the demo shops and two real projects give the same sheets with it.
- `behave` (Behave's own tests) comes from a second run with the current tool in 3 files, because its first run in this set stopped early. It has coverage but no mutants (mutation is only for Cucumber-JVM now).
- 4 or 5 projects ran at the same time on one laptop, so a scenario that depends on timing can be flaky or
  time out in one run and pass in another.

## Columns of the tables

- **Analysed:** scenarios analysed / all scenarios.
- **Redundant alone:** Given/When steps that can be removed alone / all Given/When steps checked.
- **Together:** steps that can be removed together (the largest group of each scenario, added up).
- **Exact / ddmin:** scenarios whose group search tried every set / used ddmin plus the pair check.
- **Weak check:** scenarios that still pass with every Given and When hidden.
- **Coverage of redundant steps:** strong = no product line runs only because of the step; weak = some lines do;
  not measurable = no product line of the copy runs; not measured = the scenario gives another result with
  coverage on.
- **Mutants (found):** mutants made (found by the unchanged scenario).
- **Finds lost:** found with the step but not without it, of all finds with the redundant steps; then the same for
  the group.

## Columns of the coding sheets (`NAME.csv`)

`project`, `feature`, `scenario_line`, `scenario`, `line`, `keyword`, `text`: where the step is.
`verdict`: redundant or not redundant. `in_group`: the step is in the largest group that can be removed together.
`kind`: what happened without the step (same, step breaks, check fails, check crashes, time out, other).
`reason`: what broke. `search`: exact or ddmin. `all_hidden_passes`: the scenario still passes with every Given and
When hidden. `coverage`, `lost_lines`, `mutants_found`, `mutants_lost`: from `--coverage` and `--mutation`.
`code`, `theme`, `note`: empty, for coding by hand.

## New projects

| Project | Framework | Analysed | Redundant alone | Together | Exact / ddmin | Weak check | Coverage of redundant steps | Mutants (found) | Finds lost: step, group |
|---|---|---|---|---|---|---|---|---|---|
| DCOP-Decentralised-Control-of-Intelligent-Devices | Behave | 31/31 | 12/67 | 11 | 31 / 0 | 0 | 12 not measurable | - | - |
| endless-python-sdk | Behave | 34/34 | 2/68 | 2 | 34 / 0 | 0 | 2 weak | 12 (2) | 2/2, 0/0 |
| obsidian-to-notion | Behave | 38/82 | 6/126 | 9 | 29 / 9 | 3 | 6 strong | 36 (2) | 0/2, 0/0 |
| python-pptx | Behave | 371/371 | 12/553 | 12 | 370 / 1 | 0 | 6 strong, 6 weak | 72 (24) | 7/24, 0/0 |
| terminalDrawerPython | Behave | 20/20 | 4/75 | 4 | 15 / 5 | 0 | 4 weak | 24 (8) | 2/8, 0/0 |
| valid8r | Behave | 435/452 | 560/1472 | 562 | 375 / 60 | 18 | 560 strong | 1812 (140) | 7/251, 2/81 |
| github-actions-node-ci | Cucumber.js | 15/25 | 9/46 | 9 | 14 / 1 | 2 | 8 strong, 1 not measured | 7 (7) | 0/8, 0/1 |
| javascript | Cucumber.js | 34/79 | 70/207 | 81 | 9 / 25 | 4 | 67 strong, 3 not measured | 49 (41) | 0/123, 0/37 |
| project | Cucumber.js | 13/24 | 15/52 | 15 | 8 / 5 | 2 | 10 strong, 5 not measured | 7 (7) | 0/10, 0/3 |
| acousticrules | Cucumber-JVM | 44/44 | 10/94 | 11 | 35 / 9 | 1 | 7 strong, 3 weak | 48 (20) | 2/24, 2/4 |
| back-end-framework | Cucumber-JVM | 24/24 | 18/74 | 21 | 20 / 4 | 0 | 6 strong, 12 weak | 72 (41) | 16/63, 6/15 |
| e-lesson | Cucumber-JVM | 23/23 | 8/94 | 10 | 16 / 7 | 1 | 8 not measurable | - | - |
| EventPlanner | Cucumber-JVM | 35/35 | 53/78 | 55 | 34 / 1 | 17 | 7 strong, 46 weak | 204 (72) | 50/111, 29/39 |
| finalfit | Cucumber-JVM | 37/41 | 68/119 | 67 | 31 / 6 | 11 | 48 strong, 14 weak, 6 not measurable | 143 (55) | 6/137, 6/44 |
| generic-webhook-trigger-plugin | Cucumber-JVM | 32/32 | 21/160 | 26 | 11 / 21 | 0 | 21 strong | 90 (53) | 4/74, 7/31 |
| New_Car_acce | Cucumber-JVM | 26/26 | 44/65 | 44 | 24 / 2 | 11 | 22 strong, 22 weak | 156 (26) | 6/43, 4/15 |
| PokeRally | Cucumber-JVM | 43/43 | 82/238 | 108 | 16 / 27 | 1 | 30 strong, 52 weak | 246 (59) | 20/115, 18/38 |
| request-validator | Cucumber-JVM | 34/34 | 68/122 | 83 | 25 / 9 | 17 | 25 strong, 43 weak | 198 (82) | 32/170, 31/65 |
| SW-Project | Cucumber-JVM | 51/54 | 88/135 | 96 | 49 / 2 | 19 | 43 strong, 45 weak | 288 (60) | 23/106, 23/39 |
| Sweet_Management | Cucumber-JVM | 27/28 | 34/67 | 38 | 27 / 0 | 8 | 16 strong, 18 weak | 128 (51) | 18/68, 8/15 |
| Sweet_mgt_sys | Cucumber-JVM | 43/45 | 54/67 | 54 | 40 / 2 | 33 | 10 strong, 44 weak | 216 (44) | 30/61, 5/11 |
| tennis-cucumber | Cucumber-JVM | 27/27 | 26/94 | 45 | 23 / 4 | 0 | 2 strong, 24 weak | 126 (27) | 6/37, 10/12 |
| citeproc-ruby | Cucumber-Ruby | 25/32 | 3/56 | 3 | 25 / 0 | 0 | 1 strong, 2 weak | 12 (4) | 2/5, 1/1 |
| config-me | Cucumber-Ruby | 21/22 | 20/55 | 19 | 21 / 0 | 0 | 20 not measured | - | - |
| contracts.ruby | Cucumber-Ruby | 86/88 | 22/262 | 22 | 84 / 2 | 0 | 22 strong | 90 (50) | 0/73, 0/18 |
| dozuki | Cucumber-Ruby | 31/32 | 0/62 | 0 | 31 / 0 | 0 | - | - | - |
| finitio-rb | Cucumber-Ruby | 150/150 | 27/281 | 37 | 149 / 1 | 22 | 3 strong, 24 weak | 150 (79) | 31/85, 11/28 |
| judges | Cucumber-Ruby | 52/54 | 25/64 | 26 | 51 / 1 | 18 | 23 not measurable, 2 not measured | - | - |
| latex-decode | Cucumber-Ruby | 49/49 | 0/65 | 0 | 48 / 1 | 0 | - | - | - |
| lopata | Cucumber-Ruby | 50/53 | 2/123 | 2 | 49 / 1 | 0 | 2 not measurable | - | - |
| modulesync | Cucumber-Ruby | 64/75 | 75/295 | 87 | 25 / 39 | 2 | 73 not measurable, 2 not measured | - | - |
| namae | Cucumber-Ruby | 30/33 | 10/51 | 10 | 30 / 0 | 0 | 9 strong, 1 weak | 48 (22) | 0/27, 0/5 |
| odm_sl | Cucumber-Ruby | 27/29 | 2/41 | 2 | 26 / 1 | 0 | 2 not measurable | - | - |
| sugar_utils | Cucumber-Ruby | 18/33 | 6/25 | 5 | 18 / 0 | 0 | 6 not measurable | - | - |
| table_print | Cucumber-Ruby | 33/36 | 10/149 | 11 | 19 / 14 | 0 | 9 strong, 1 weak | 24 (18) | 1/51, 0/16 |
| **Total (35 projects)** |  | 2073/2260 | 1466/5602 (26.2%) | 1587 | 1812 / 260 | 190 | 938 strong, 363 weak, 132 not measurable, 33 not measured | 4258 (994) | 265/1678, 163/518 |

## Older projects (till now)

| Project | Framework | Analysed | Redundant alone | Together | Exact / ddmin | Weak check | Coverage of redundant steps | Mutants (found) | Finds lost: step, group |
|---|---|---|---|---|---|---|---|---|---|
| atmosphere | Behave | 47/48 | 47/94 | 47 | 47 / 0 | 0 | 47 weak | 282 (108) | 38/108, 0/0 |
| automate-home | Behave | 115/115 | 185/792 | 190 | 0 / 115 | 0 | 72 strong, 113 weak | 534 (188) | 98/404, 71/123 |
| behave | Behave | 416/536 | 460/1286 | 736 | 305 / 101 | 52 | 230 strong, 230 weak | - | - |
| behave-asl | Behave | 264/264 | 82/947 | 99 | 214 / 50 | 4 | 16 strong, 66 weak | 432 (145) | 23/176, 26/47 |
| behave-pandas | Behave | 27/27 | 0/57 | 0 | 27 / 0 | 0 | - | - | - |
| behave-restful | Behave | 50/78 | 3/103 | 3 | 48 / 0 | 0 | 3 weak | 18 (8) | 3/8, 0/0 |
| behavex | Behave | 199/204 | 178/405 | 178 | 198 / 0 | 1 | 178 strong | 972 (326) | 15/354, 3/25 |
| cel-python | Behave | 477/846 | 22/620 | 22 | 469 / 8 | 0 | 17 strong, 5 weak | 126 (73) | 9/78, 2/5 |
| Implementation | Behave | 9/9 | 1/17 | 1 | 9 / 0 | 1 | 1 strong | - | - |
| loveletter | Behave | 22/22 | 10/61 | 16 | 22 / 0 | 0 | 2 strong, 8 weak | 48 (6) | 2/9, 0/3 |
| mqtt-io | Behave | 38/41 | 36/269 | 64 | 7 / 31 | 0 | 14 strong, 22 weak | 132 (52) | 25/93, 19/28 |
| onetime | Behave | 15/15 | 3/38 | 5 | 15 / 0 | 1 | 3 not measurable | - | - |
| parcoursup | Behave | 15/31 | 6/56 | 6 | 15 / 0 | 0 | 6 strong | 30 (6) | 0/7, 0/1 |
| pyArchimate | Behave | 86/141 | 60/279 | 52 | 76 / 10 | 1 | 51 strong, 9 weak | 234 (61) | 9/108, 6/23 |
| python-docx | Behave | 239/239 | 6/364 | 8 | 238 / 1 | 2 | 3 strong, 3 weak | 36 (11) | 2/11, 5/5 |
| quantarhei | Behave | 55/61 | 10/205 | 10 | 43 / 12 | 0 | 10 weak | 48 (24) | 18/31, 5/7 |
| quizzer | Behave | 21/21 | 9/58 | 12 | 15 / 5 | 4 | 1 strong, 8 weak | 60 (27) | 3/24, 3/4 |
| snap | Behave | 68/68 | 73/612 | 73 | 0 / 68 | 0 | 4 strong, 69 weak | 282 (187) | 73/291, 45/94 |
| todone | Behave | 23/24 | 5/80 | 6 | 18 / 5 | 0 | 3 strong, 2 weak | 30 (21) | 3/21, 3/5 |
| finitio.js | Cucumber.js | 216/216 | 40/391 | 50 | 214 / 0 | 22 | 40 strong | 240 (31) | 0/31, 0/7 |
| Gherklin | Cucumber.js | 85/85 | 44/172 | 44 | 85 / 0 | 0 | 44 strong | - | - |
| HowDone | Cucumber.js | 158/164 | 1/321 | 1 | 158 / 0 | 0 | 1 strong | 6 (5) | 0/5, 0/0 |
| Pharaoh-js | Cucumber.js | 318/318 | 299/1073 | 324 | 281 / 37 | 14 | 180 strong, 119 weak | 1164 (463) | 75/708, 48/198 |
| quick-translate | Cucumber.js | 4/4 | 2/12 | 2 | 4 / 0 | 0 | 2 weak | 12 (12) | 6/12, 0/0 |
| scrybble | Cucumber.js | 8/11 | 9/39 | 9 | 5 / 3 | 0 | 9 strong | 6 (6) | 0/9, 0/3 |
| veggies | Cucumber.js | 30/51 | 15/58 | 22 | 28 / 2 | 5 | 5 strong, 10 weak | 60 (14) | 1/26, 1/7 |
| 02160_roborally | Cucumber-JVM | 25/34 | 12/86 | 16 | 21 / 4 | 0 | 3 strong, 9 weak | 66 (28) | 12/32, 8/17 |
| 02161-Exam-Project | Cucumber-JVM | 78/78 | 109/335 | 110 | 60 / 18 | 10 | 32 strong, 77 weak | - | - |
| 02161-Software-Engineering-Project | Cucumber-JVM | 72/72 | 76/345 | 112 | 34 / 38 | 5 | 23 strong, 53 weak | - | - |
| cucumber-jutils | Cucumber-JVM | 96/98 | 140/319 | 198 | 77 / 17 | 49 | 85 strong, 55 weak | 348 (137) | 28/342, 105/120 |
| example-project | Cucumber-JVM | 28/28 | 36/36 | 36 | 21 / 0 | 21 | 36 not measurable | - | - |
| flight-booking-clean-architecture | Cucumber-JVM | 6/10 | 10/13 | 7 | 6 / 0 | 0 | 5 strong, 5 weak | 36 (9) | 2/13, 0/3 |
| java-algorand-sdk | Cucumber-JVM | 113/134 | 73/322 | 85 | 103 / 10 | 4 | 67 strong, 6 weak | 396 (249) | 11/266, 16/17 |
| java-sdk | Cucumber-JVM | 39/46 | 16/131 | 16 | 35 / 4 | 0 | 2 strong, 14 weak | 96 (37) | 2/37, 0/0 |
| liquibase-linter-core | Cucumber-JVM | 110/110 | 46/357 | 151 | 101 / 9 | 46 | 46 weak | 276 (75) | 75/75, 75/75 |
| markdown-to-asciidoc | Cucumber-JVM | 80/80 | 0/160 | 0 | 80 / 0 | 0 | - | - | - |
| up-java | Cucumber-JVM | 8/8 | 2/22 | 2 | 6 / 2 | 0 | 2 weak | 10 (4) | 4/4, 0/0 |
| active_cucumber | Cucumber-Ruby | 36/36 | 5/60 | 5 | 36 / 0 | 0 | 5 weak | 30 (18) | 8/18, 0/0 |
| asciidoctor | Cucumber-Ruby | 59/59 | 0/121 | 0 | 59 / 0 | 0 | - | - | - |
| bibtex-ruby | Cucumber-Ruby | 33/33 | 7/60 | 7 | 32 / 1 | 0 | 3 strong, 4 weak | 18 (6) | 1/14, 1/4 |
| cql | Cucumber-Ruby | 54/54 | 90/248 | 93 | 25 / 29 | 1 | 81 strong, 9 weak | 204 (101) | 2/273, 7/92 |
| cuke_cataloger | Cucumber-Ruby | 50/50 | 19/119 | 19 | 49 / 1 | 0 | 6 strong, 13 weak | 114 (53) | 27/53, 0/0 |
| cuke_linter | Cucumber-Ruby | 69/75 | 25/235 | 40 | 50 / 19 | 4 | 9 strong, 16 weak | 138 (64) | 25/70, 20/30 |
| cuke_modeler | Cucumber-Ruby | 119/119 | 52/459 | 79 | 87 / 32 | 0 | 17 strong, 35 weak | 216 (117) | 76/161, 82/117 |
| edtf-ruby | Cucumber-Ruby | 35/35 | 0/35 | 0 | 29 / 0 | 0 | - | - | - |
| ftpd | Cucumber-Ruby | 155/270 | 50/536 | 53 | 138 / 17 | 2 | 39 strong, 11 weak | 240 (101) | 13/115, 2/15 |
| gimme | Cucumber-Ruby | 24/27 | 5/55 | 9 | 23 / 1 | 3 | 2 strong, 3 weak | 36 (17) | 5/15, 5/7 |
| hiera-eyaml | Cucumber-Ruby | 53/80 | 18/115 | 22 | 47 / 6 | 3 | 18 strong | 18 (1) | 1/1, 0/0 |
| Macros4Cuke | Cucumber-Ruby | 9/19 | 0/9 | 0 | 9 / 0 | 0 | - | - | - |
| pio | Cucumber-Ruby | 270/275 | 6/282 | 6 | 268 / 0 | 2 | 3 strong, 3 weak | 36 (8) | 6/8, 0/0 |
| reek | Cucumber-Ruby | 109/109 | 45/294 | 46 | 101 / 8 | 0 | 45 strong | 210 (40) | 1/47, 0/4 |
| rspec-mocks | Cucumber-Ruby | 30/91 | 3/70 | 3 | 28 / 2 | 0 | 3 not measured | - | - |
| uk_account_validator | Cucumber-Ruby | 20/20 | 3/52 | 3 | 20 / 0 | 0 | 3 strong | 18 (6) | 0/6, 0/0 |
| **Total (53 projects)** |  | 4785/5689 | 2454/13285 (18.5%) | 3098 | 4086 / 666 | 257 | 1320 strong, 1092 weak, 39 not measurable, 3 not measured | 7258 (2845) | 702/4064, 558/1086 |
