# check_demo_shop.py: compares the coding sheet of bdd-tool.py on the demo shop with the right answers.
# The right answers were worked out by hand from features/steps/shop_steps.py and the shop code.
# First run:   .\bdd-tool Projects\demo_shop
# Then:        python check_demo_shop.py            (reads reports/demo_shop.csv)
# The Cucumber.js, Cucumber-JVM and Cucumber-Ruby demo shops have the same feature files and the same right answers:
#              .\bdd-tool Projects\demo_shop_js       then  python check_demo_shop.py reports\demo_shop_js.csv
#              .\bdd-tool Projects\demo_shop_java     then  python check_demo_shop.py reports\demo_shop_java.csv
#              .\bdd-tool Projects\demo_shop_ruby     then  python check_demo_shop.py reports\demo_shop_ruby.csv
import csv
import sys
from pathlib import Path

# one row per Given/When step: file, scenario line, step line, right verdict, in the group, why needed
#   verdict  R = redundant, N = not redundant
#   group    y = in the group, n = not in the group, 1 = Bob's copy-paste login: exactly ONE of lines 22 and 23 is in the group
#   why      sb = step breaks, cf = check fails, cc = check crashes, - = nothing breaks (redundant)
RIGHT = """
coupons 8 4 N n sb | coupons 8 5 R y - | coupons 8 6 N n sb | coupons 8 9 N n sb
coupons 8 10 N n sb | coupons 8 11 R y - | coupons 8 12 N n cf | coupons 8 13 N n cf
coupons 16 4 N n sb | coupons 16 5 R y - | coupons 16 6 R y - | coupons 16 17 N n cc
coupons 20 4 N n sb | coupons 20 5 R y - | coupons 20 6 N n sb | coupons 20 21 N n sb
coupons 20 22 R 1 - | coupons 20 23 R 1 - | coupons 20 24 N n sb | coupons 20 25 N n cf
cart 3 4 N n sb | cart 3 5 R y - | cart 3 6 N n cc
cache 3 4 R y - | cache 3 5 R y - | cache 8 9 N n cc
delivery 8 4 N n sb | delivery 8 5 N y sb | delivery 8 6 R y - | delivery 8 9 R y -
delivery 8 10 N n cf | delivery 8 11 N n cc
delivery 16 4 N n sb | delivery 16 5 N y sb | delivery 16 6 N y sb | delivery 16 17 R y -
delivery 16 18 N n cc | delivery 16 19 R y - | delivery 16 20 N n cc
delivery 23 4 N n sb | delivery 23 5 N y sb | delivery 23 6 R y - | delivery 23 24 N n cc
delivery 23 25 N n cf | delivery 23 26 N y sb | delivery 23 27 N y cf
shop_info 3 4 N n sb | shop_info 3 8 R y - | shop_info 3 12 N n cc
shop_info 15 16 N n sb | shop_info 15 17 R y - | shop_info 15 21 N n cc
shop_info 24 25 R y - | shop_info 24 26 N n cf | shop_info 32 33 N n cc
coupon_codes 3 4 N n sb | coupon_codes 3 5 N n sb | coupon_codes 3 6 N n sb | coupon_codes 3 7 N n sb
coupon_codes 3 8 R y - | coupon_codes 3 9 N n sb | coupon_codes 3 10 N n cf
more_kinds 3 4 N n sb | more_kinds 3 5 N n sb | more_kinds 3 6 N n sb | more_kinds 3 7 R 1 - | more_kinds 3 8 R 1 -
more_kinds 3 9 N n sb | more_kinds 3 10 N n cf
more_kinds 13 14 R y - | more_kinds 13 15 N n sb | more_kinds 13 16 N n cc
more_kinds 20 21 N n sb | more_kinds 20 22 R y - | more_kinds 20 23 N n sb | more_kinds 20 24 N n sb
more_kinds 20 25 N n sb | more_kinds 20 26 N n cf
more_kinds 29 30 N n sb | more_kinds 29 31 N n cc | more_kinds 29 32 N y sb | more_kinds 29 33 N n cf
more_kinds 29 34 N y sb | more_kinds 29 35 N y cf
more_kinds 38 39 N n sb | more_kinds 38 40 N n sb | more_kinds 38 41 N n cc | more_kinds 38 42 N n cf
weak_checks 3 4 N n sb | weak_checks 3 5 N n sb | weak_checks 3 6 R y -
weak_checks 9 10 N n sb | weak_checks 9 11 N n sb | weak_checks 9 12 N y sb | weak_checks 9 13 R y -
weak_checks 9 14 N n sb | weak_checks 9 15 N n cf
weak_checks 18 19 N n sb | weak_checks 18 20 N y sb | weak_checks 18 21 R y - | weak_checks 18 22 N n sb
weak_checks 18 23 R y -
"""
# weak_checks.feature has three kinds seen in real projects. The tool is right by its own rule
# (the scenario gives the same result without the step), but the verdict is misleading, so each gets a NOTE below:
# 3 = a check that something did NOT happen, 9 = a check that accepts any error, 18 = checks written as Given/When
# more_kinds.feature has five kinds the shop did not have before: 3 = the same login in other words
# (one of lines 7 and 8 is in the group), 13 = a step that does nothing, 20 = a step a hook already does (@accounts_hook),
# 29 = three steps that can only be hidden together, 38 = a wait step that is needed
WHY = {"sb": "step breaks", "cf": "check fails", "cc": "check crashes", "-": "same"}

# why a step can be missing from the sheet (known limits of the tool)
MISSING_BECAUSE = {
    ("cache", 8, 9): "the scenario fails when run alone (it needs the cache of the scenario before), so it is left out",
}
# right for the scenario alone, but not for the whole suite
NOTE = {("cache", 3, 4): "right inside its scenario, but the NEXT scenario needs it",
        ("cache", 3, 5): "right, but only because the Then step checks nothing (assert True)",
        ("weak_checks", 3, 6): "right, but misleading: the Then only checks that something did NOT happen (no discount), "
                               "so the action the scenario is about looks redundant",
        ("weak_checks", 9, 13): "right, but misleading: the check accepts any refusal; without the login the coupon is "
                                "refused for another reason (not logged in instead of unknown coupon)",
        ("weak_checks", 18, 21): "right, but the step is a check written as a Given: hiding it removes a check, not set-up",
        ("weak_checks", 18, 23): "right, but the step is a check written as a When: hiding it removes a check, not an action"}
# a wrong "in_group" that comes from a known limit of the group search: ddmin and the pair check never try a group of
# three steps, and here the three steps can only be hidden all together (any one or two of them break the scenario)
KNOWN_LIMIT = {("more_kinds", 29, 32), ("more_kinds", 29, 34), ("more_kinds", 29, 35)}


def main():
    sheet = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent / "reports" / "demo_shop.csv")
    found = {}
    for row in csv.DictReader(open(sheet, encoding="utf-8-sig")):
        name = row["feature"].split("/")[-1].replace(".feature", "")
        found[(name, int(row["scenario_line"]), int(row["line"]))] = row

    right = [r.split() for r in RIGHT.replace("|", "\n").splitlines() if r.strip()]
    counts = {"right": 0, "wrong": 0, "limit": 0, "missing": 0}
    bob = {}                                                 # Bob's two logins: which of the two lines is in the group
    for name, scenario, line, verdict, group, why in right:
        key = (name, int(scenario), int(line))
        row = found.pop(key, None)
        where = "%s.feature:%s line %s" % (name, scenario, line)
        if row is None:
            counts["missing"] += 1
            print("MISSING  %s  (%s)" % (where, MISSING_BECAUSE.get(key, "not in the coding sheet")))
            continue
        problems = []
        want = "redundant" if verdict == "R" else "not redundant"
        if row["verdict"] != want:
            problems.append("verdict %s, right: %s" % (row["verdict"], want))
        if group == "1":
            bob.setdefault((name, scenario), []).append((line, row["in_group"]))
        elif row["in_group"] != ("yes" if group == "y" else "no"):
            problems.append("in_group %s, right: %s" % (row["in_group"], "yes" if group == "y" else "no"))
        if row["kind"] != WHY[why]:
            problems.append("kind %s, right: %s" % (row["kind"], WHY[why]))
        limit = key in KNOWN_LIMIT and len(problems) == 1 and problems[0].startswith("in_group")
        counts["limit" if limit else "wrong" if problems else "right"] += 1
        note = ("   note: " + NOTE[key]) if key in NOTE and not problems else ""
        if limit:
            note = "   known limit: no group of three is tried"
        print("%s  %s  %s%s" % ("LIMIT  " if limit else "WRONG  " if problems else "ok     ", where,
                                "; ".join(problems) or row["verdict"], note))
    for (name, scenario), marks in bob.items():
        ok = sorted(m for _, m in marks) == ["no", "yes"]
        print("%s  %s.feature:%s Bob's two logins (%s): %s" % ("ok     " if ok else "WRONG  ", name, scenario,
              ", ".join(n for n, _ in marks), "one of them is in the group" if ok else
              "in_group %s, right: exactly one" % [m for _, m in marks]))
    for key in found:
        print("EXTRA    %s  (a row the right answers do not have)" % (key,))
    print("\n%d right, %d wrong, %d known limit, %d missing, %d extra rows"
          % (counts["right"], counts["wrong"], counts["limit"], counts["missing"], len(found)))


if __name__ == "__main__":
    main()
