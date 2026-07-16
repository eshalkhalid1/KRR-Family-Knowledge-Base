"""
self_check.py  —  Unit Project 3
=========================================================
Runs a battery of queries against your Neo4j graph and compares the
answers to what they SHOULD be for the sample family.  Prints PASS / FAIL
for each one.  This is a quick way to prove everything works -- and it
doubles as your "Demonstration" deliverable (screenshot the output).

Before running this:
    1. Neo4j database is running in Neo4j Desktop
    2. python seed_sample_data.py     (loads the sample family)

Then:
    python self_check.py
"""

from graph_kb import FamilyGraphKB


def check(kb):
    # each test: (relation, person, expected set of names)
    RELATION_TESTS = [
        ("father", "ali", {"tariq"}),
        ("mother", "ali", {"rabia"}),
        ("father", "hamza", {"ali"}),
        ("mother", "hamza", {"ayesha"}),
        ("parent", "hamza", {"ali", "ayesha"}),
        ("child", "ali", {"hamza", "maryam"}),
        ("child", "tariq", {"ali", "zainab"}),
        ("sibling", "ali", {"zainab"}),
        ("brother", "amna", {"omar"}),
        ("sister", "omar", {"amna"}),
        ("grandfather", "hamza", {"tariq"}),
        ("grandmother", "hamza", {"rabia"}),
        ("grandparent", "ibrahim", {"ali", "ayesha"}),
        ("grandchild", "tariq", {"hamza", "maryam", "omar", "amna"}),
        ("great_grandparent", "ibrahim", {"tariq", "rabia"}),
        ("uncle", "omar", {"ali"}),
        ("aunt", "omar", {"hira"}),
        ("aunt", "hamza", {"zainab"}),
        ("cousin", "hamza", {"omar", "amna"}),
        ("cousin", "omar", {"hamza", "maryam"}),
        ("spouse", "ali", {"ayesha"}),
        ("husband", "ayesha", {"ali"}),
        ("wife", "ali", {"ayesha"}),
        ("ancestor", "ibrahim", {"ali", "ayesha", "hamza", "rabia", "sofia", "tariq"}),
        ("descendant", "tariq", {"ali", "amna", "hamza", "ibrahim", "maryam", "omar", "zainab"}),
        ("father_in_law", "ayesha", {"tariq"}),
        ("mother_in_law", "ayesha", {"rabia"}),
    ]

    passed = failed = 0
    for relation, person, expected in RELATION_TESTS:
        got = set(kb.get_relation(relation, person))
        ok = got == expected
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {relation} of {person}: got {sorted(got)}"
              + ("" if ok else f"  (expected {sorted(expected)})"))

    # DOB
    dob = kb.get_dob("ali")
    ok = dob == "1975"
    passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)
    print(f"[{'PASS' if ok else 'FAIL'}] dob of ali: got {dob} (expected 1975)")

    # a discovery check: common ancestors of hamza and omar
    ca = set(kb.common_ancestors("hamza", "omar"))
    ok = ca == {"tariq", "rabia"}
    passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)
    print(f"[{'PASS' if ok else 'FAIL'}] common ancestors of hamza & omar: "
          f"got {sorted(ca)} (expected ['rabia', 'tariq'])")

    print("\n" + "=" * 50)
    print(f"  RESULT:  {passed} passed, {failed} failed")
    print("=" * 50)


if __name__ == "__main__":
    kb = FamilyGraphKB()
    try:
        check(kb)
    finally:
        kb.close()
