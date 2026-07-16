"""
seed_sample_data.py  —  Unit Project 3
=========================================================
Loads the sample Pakistani family (the same one from Assignment 1)
into the Neo4j graph so you have data to demo immediately.

Run this ONCE before chatting:   python seed_sample_data.py

It clears any old data first, then creates all Person nodes and their
PARENT_OF / MARRIED_TO relationships.  Safe to run again any time --
it just rebuilds the sample graph from scratch.
"""

from graph_kb import FamilyGraphKB

# --- FACT 1 & 2: gender (male / female) ---
MALES   = ["ali", "ahmad", "hamza", "usman", "bilal",
           "tariq", "zaid", "omar", "hassan", "ibrahim"]
FEMALES = ["ayesha", "fatima", "zainab", "maryam", "sana",
           "hira", "nadia", "rabia", "amna", "sofia"]

# --- FACT 3: parent(parent, child) ---
PARENTS = [
    ("tariq", "ali"), ("tariq", "zainab"), ("rabia", "ali"), ("rabia", "zainab"),
    ("usman", "ahmad"), ("usman", "hira"), ("nadia", "ahmad"), ("nadia", "hira"),
    ("ali", "hamza"), ("ali", "maryam"), ("ayesha", "hamza"), ("ayesha", "maryam"),
    ("zainab", "omar"), ("zainab", "amna"), ("ahmad", "omar"), ("ahmad", "amna"),
    ("hamza", "ibrahim"), ("sofia", "ibrahim"),
]

# --- FACT 4: dob(name, year) ---
DOBS = {
    "tariq": 1950, "rabia": 1953, "usman": 1948, "nadia": 1951,
    "ali": 1975, "ayesha": 1977, "zainab": 1978, "ahmad": 1973, "hira": 1976,
    "hamza": 2000, "sofia": 2002, "maryam": 2003, "omar": 2001,
    "amna": 2004, "ibrahim": 2025,
}

# --- FACT 5: married(husband, wife) ---
MARRIAGES = [
    ("tariq", "rabia"), ("usman", "nadia"), ("ali", "ayesha"),
    ("ahmad", "zainab"), ("hamza", "sofia"),
]


def seed():
    kb = FamilyGraphKB()

    # 1. wipe the graph clean so we start fresh
    kb._write("MATCH (n) DETACH DELETE n")

    # 2. (optional) make sure names are unique
    kb._write("CREATE CONSTRAINT person_name IF NOT EXISTS "
              "FOR (p:Person) REQUIRE p.name IS UNIQUE")

    # 3. add all the facts
    for name in MALES:
        kb.add_gender(name, "male")
    for name in FEMALES:
        kb.add_gender(name, "female")
    for parent, child in PARENTS:
        kb.add_parent(parent, child)
    for name, year in DOBS.items():
        kb.add_dob(name, year)
    for husband, wife in MARRIAGES:
        kb.add_married(husband, wife)

    s = kb.stats()
    print("Sample family loaded into Neo4j!")
    print(f"  People            : {s['people']}  ({s['males']} male, {s['females']} female)")
    print(f"  PARENT_OF edges   : {s['parent_of']}")
    print(f"  MARRIED_TO edges  : {s['married_to']}")
    print("\nYou can now run:  python main_a3.py")
    kb.close()


if __name__ == "__main__":
    seed()
