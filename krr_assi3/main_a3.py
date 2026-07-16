"""
main_a3.py  —  Unit Project 3  (Family Chatbot on Neo4j)
=========================================================
Same chatbot design as Assignment 2:

    user text  ->  AIML matches a pattern and sets predicates
               ->  Python reads the predicates (action / relation / ...)
               ->  Python does the work using Neo4j (graph_kb.py)
               ->  Python prints a natural-language answer
"""

import os
from aiml import Kernel
from graph_kb import FamilyGraphKB

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
AIML_FILE = os.path.join(BASE_DIR, "chat_a3.aiml")

RELATION_LABELS = {
    "father":           ("the father of",          "the father of"),
    "mother":           ("the mother of",           "the mother of"),
    "parent":           ("a parent of",             "parents of"),
    "child":            ("a child of",              "children of"),
    "son":              ("a son of",                "sons of"),
    "daughter":         ("a daughter of",           "daughters of"),
    "sibling":          ("a sibling of",            "siblings of"),
    "brother":          ("a brother of",            "brothers of"),
    "sister":           ("a sister of",             "sisters of"),
    "grandparent":      ("a grandparent of",        "grandparents of"),
    "grandfather":      ("the grandfather of",      "the grandfather of"),
    "grandmother":      ("the grandmother of",      "the grandmother of"),
    "grandchild":       ("a grandchild of",         "grandchildren of"),
    "grandson":         ("a grandson of",           "grandsons of"),
    "granddaughter":    ("a granddaughter of",      "granddaughters of"),
    "uncle":            ("an uncle of",             "uncles of"),
    "aunt":             ("an aunt of",              "aunts of"),
    "nephew":           ("a nephew of",             "nephews of"),
    "niece":            ("a niece of",              "nieces of"),
    "cousin":           ("a cousin of",             "cousins of"),
    "spouse":           ("the spouse of",           "the spouse of"),
    "husband":          ("the husband of",          "the husband of"),
    "wife":             ("the wife of",             "the wife of"),
    "ancestor":         ("an ancestor of",          "ancestors of"),
    "descendant":       ("a descendant of",         "descendants of"),
    "great_grandparent":("a great-grandparent of",  "great-grandparents of"),
    "great_grandfather":("the great-grandfather of","the great-grandfather of"),
    "great_grandmother":("the great-grandmother of","the great-grandmother of"),
    "father_in_law":    ("the father-in-law of",    "the father-in-law of"),
    "mother_in_law":    ("the mother-in-law of",    "the mother-in-law of"),
    "son_in_law":       ("a son-in-law of",         "sons-in-law of"),
    "daughter_in_law":  ("a daughter-in-law of",    "daughters-in-law of"),
    "brother_in_law":   ("a brother-in-law of",     "brothers-in-law of"),
    "sister_in_law":    ("a sister-in-law of",      "sisters-in-law of"),
    "friend":           ("a friend of",              "friends of"),
}


def _join_names(names):
    names = [n.capitalize() for n in names]
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


# =========================================================
#  BUILD A QUERY ANSWER
# =========================================================
def build_query_response(kb, relation, person, query_type, person2=None):
    labels = RELATION_LABELS.get(relation, (relation, relation))
    singular_label, plural_label = labels
    person_cap = person.capitalize()

    if query_type == "dob":
        year = kb.get_dob(person)
        if year:
            return f"{person_cap} was born in {year}."
        return (f"Sorry, I don't have the birth year of {person_cap} yet. "
                f"Tell me: {person_cap} WAS BORN IN <year>")

    if query_type == "verify":
        p2_cap = person2.capitalize() if person2 else "?"
        names = kb.get_relation(relation, person)
        if person2 and person2.lower() in [n.lower() for n in names]:
            return f"Yes, {p2_cap} is {singular_label} {person_cap}."
        return f"No, {p2_cap} is not {singular_label} {person_cap}."

    names = kb.get_relation(relation, person)
    if not names:
        return (f"Sorry, I don't know anyone who is {singular_label} "
                f"{person_cap} yet. Teach me first!")

    if query_type == "single" or len(names) == 1:
        return f"{_join_names(names)} is {singular_label} {person_cap}."
    return f"{_join_names(names)} are {plural_label} {person_cap}."


# =========================================================
#  STORE A NEW FACT INTO THE GRAPH
# =========================================================
def handle_add_fact(kb, fact_type, person1, person2=None):
    p1 = person1.strip().lower()

    if fact_type in ("male", "female"):
        if kb.fact_exists_gender(p1, fact_type):
            return f"I already know that {p1.capitalize()} is {fact_type}."
        kb.add_gender(p1, fact_type)
        return f"Saved! {p1.capitalize()} is now a {fact_type} node in the graph."

    if fact_type == "parent":
        p2 = person2.strip().lower()
        kb.add_parent(p1, p2)
        return (f"Saved! Added relationship "
                f"({p1.capitalize()})-[:PARENT_OF]->({p2.capitalize()}).")

    if fact_type == "dob":
        year = person2.strip()
        if not year.isdigit():
            return "Sorry, the birth year must be a number like 1990."
        kb.add_dob(p1, year)
        return (f"Saved! {p1.capitalize()}'s date of birth ({year}) "
                f"was stored on the graph.")

    if fact_type == "married":
        p2 = person2.strip().lower()
        kb.add_married(p1, p2)
        return (f"Saved! Added relationship "
                f"({p1.capitalize()})-[:MARRIED_TO]->({p2.capitalize()}).")

    if fact_type == "friend":
        p2 = person2.strip().lower()
        kb.add_friend(p1, p2)
        return (f"Saved! Added relationship "
                f"({p1.capitalize()})-[:FRIEND_OF]-({p2.capitalize()}).")

    return "Sorry, I don't know how to save that type of fact."


# =========================================================
#  GRAPH ANALYSIS + DISCOVERY ANSWERS
# =========================================================
def handle_stats(kb):
    s = kb.stats()
    return (
        "Here is a summary of the graph:\n"
        f"  People (nodes)          : {s['people']}  ({s['males']} male, {s['females']} female)\n"
        f"  PARENT_OF relationships : {s['parent_of']}\n"
        f"  MARRIED_TO relationships: {s['married_to']}"
    )


def handle_schema(kb):
    s = kb.schema_info()
    return (
        "Graph schema:\n"
        f"  Node labels        : {', '.join(s['labels']) or '(none)'}\n"
        f"  Relationship types : {', '.join(s['relationships']) or '(none)'}\n"
        f"  Property keys      : {', '.join(s['properties']) or '(none)'}"
    )


def handle_connected(kb):
    name, degree = kb.most_connected()
    if not name:
        return "The graph is empty, so there is no most-connected person yet."
    return (f"{name.capitalize()} is the most connected person, "
            f"with {degree} family relationships.")


def handle_discover(kb, discover_type, a=None, b=None):

    # ── common ancestors ───────────────────────────────────────────
    if discover_type == "mutual":
        names = kb.common_ancestors(a, b)
        if not names:
            return (f"{a.capitalize()} and {b.capitalize()} have no "
                    f"common ancestor in the graph.")
        return (f"{a.capitalize()} and {b.capitalize()} share these "
                f"common ancestors: {_join_names(names)}.")

    # ── shortest path  (NOW WITH RELATIONSHIP LABELS) ─────────────
    if discover_type == "path":
        names, length, steps = kb.relationship_path(a, b)
        if not names:
            return (f"I could not find any family connection between "
                    f"{a.capitalize()} and {b.capitalize()}.")

        # If directly connected (1 link) → say exactly what the link is
        if length == 1:
            return steps[0].capitalize() + "."

        # Multiple links → show each step on its own line
        steps_str = "\n  ".join(steps)
        return (f"{a.capitalize()} and {b.capitalize()} are connected "
                f"through {length} link(s):\n  {steps_str}")

    # ── suggest possible marriages ─────────────────────────────────
    if discover_type == "suggest":
        pairs = kb.suggest_marriages()
        if not pairs:
            return "I found no hidden relationships to suggest right now."
        lines = [
            f"  {pa.capitalize()} & {pb.capitalize()} "
            f"(they share a child, {c.capitalize()}) -- possibly married?"
            for (pa, pb, c) in pairs
        ]
        return (
            "Knowledge discovery -- these people share a child but "
            "have no marriage on record:\n" + "\n".join(lines)
        )

    return "I'm not sure what to discover. Try: HOW ARE ALI AND OMAR RELATED"


def handle_show_facts(kb):
    facts = kb.all_facts()
    if not facts:
        return "I don't know any facts yet! Teach me some. Try: ALI IS A MALE"
    return ("Here is everything I know (read back from the graph):\n  "
            + "\n  ".join(facts))


# =========================================================
#  ROUTER
# =========================================================
def process_input(bot, kb, user_input):
    for p in ("action", "fact_type", "person1", "person2",
              "relation", "person", "query_type", "discover_type"):
        bot.setPredicate(p, "")

    aiml_response = bot.respond(user_input)

    action     = bot.getPredicate("action").strip().lower()
    fact_type  = bot.getPredicate("fact_type").strip().lower()
    person1    = bot.getPredicate("person1").strip()
    person2    = bot.getPredicate("person2").strip()
    relation   = bot.getPredicate("relation").strip().lower()
    person     = bot.getPredicate("person").strip().lower()
    query_type = bot.getPredicate("query_type").strip().lower()
    discover   = bot.getPredicate("discover_type").strip().lower()

    if action == "add_fact" and fact_type and person1:
        return handle_add_fact(kb, fact_type, person1, person2 or None)

    if action == "query" and relation and person:
        return build_query_response(kb, relation, person, query_type, person2 or None)

    if action == "show_facts":
        return handle_show_facts(kb)

    if action == "stats":
        return handle_stats(kb)

    if action == "schema":
        return handle_schema(kb)

    if action == "connected":
        return handle_connected(kb)

    if action == "discover":
        return handle_discover(kb, discover, person1 or None, person2 or None)

    return aiml_response


# =========================================================
#  MAIN CHAT LOOP
# =========================================================
def main():
    bot = Kernel()
    bot.learn(AIML_FILE)
    print("AIML bot loaded.")

    try:
        kb = FamilyGraphKB()
        kb.stats()
        print("Connected to Neo4j graph database.")
        kb.update_family_relationships()
    except Exception as e:
        print("\n[ERROR] Could not connect to Neo4j.")
        print("        Make sure your database is RUNNING in Neo4j Desktop,")
        print("        and that the password in graph_kb.py is correct.")
        print("        Technical detail:", e)
        return

    print("\n" + "=" * 62)
    print("  Family Chatbot A3 (Neo4j)  --  type 'quit' to stop")
    print("=" * 62)
    print("  Teach : ALI IS A MALE            /  TARIQ IS PARENT OF ALI")
    print("  Teach : ALI WAS BORN IN 1975     /  ALI IS MARRIED TO AYESHA")
    print("  Ask   : WHO IS THE FATHER OF ALI /  WHO ARE THE COUSINS OF HAMZA")
    print("  Graph : SHOW GRAPH STATS         /  WHO IS THE MOST CONNECTED PERSON")
    print("  Find  : HOW ARE ALI AND OMAR RELATED")
    print("  Other : SHOW FACTS")
    print("=" * 62 + "\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            user_input = "quit"

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Bot: Goodbye! Your knowledge is safely stored in the Neo4j graph.")
            break

        print("Bot:", process_input(bot, kb, user_input), "\n")

    kb.close()


if __name__ == "__main__":
    main()
