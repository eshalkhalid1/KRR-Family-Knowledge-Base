"""
Family Chatbot - Assignment 2
- Learns new facts through natural language
- Saves facts to family_kb_a2.pl automatically
- Also answers queries from the updated KB
"""

import os
import pytholog as pl
from aiml import Kernel

# ─────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
KB_FILE   = os.path.join(BASE_DIR, "family_kb_a2.pl")
AIML_FILE = os.path.join(BASE_DIR, "chat_a2.aiml")

# ─────────────────────────────────────────────
# LOAD AIML BOT
# ─────────────────────────────────────────────
bot = Kernel()
bot.learn(AIML_FILE)
print("✅  AIML bot loaded.")

# ─────────────────────────────────────────────
# LOAD KB (will reload after each new fact)
# ─────────────────────────────────────────────
def load_kb():
    kb = pl.KnowledgeBase("family_kb")
    kb.from_file(KB_FILE)
    return kb

kb = load_kb()
print("✅  Prolog KB loaded.")


# ─────────────────────────────────────────────
# CHECK IF FACT ALREADY EXISTS IN FILE
# ─────────────────────────────────────────────
def fact_exists(new_fact):
    with open(KB_FILE, 'r') as f:
        return new_fact in f.read()


# ─────────────────────────────────────────────
# WRITE NEW FACT TO PROLOG FILE
# ─────────────────────────────────────────────
def save_fact_to_file(fact_type, person1, person2=None):
    """Build a Prolog fact string and append it to the KB file."""

    person1 = person1.strip().lower()

    # Build the fact string
    if fact_type == "male":
        new_fact = f"male({person1})."

    elif fact_type == "female":
        new_fact = f"female({person1})."

    elif fact_type == "parent":
        person2 = person2.strip().lower()
        new_fact = f"parent({person1},{person2})."

    elif fact_type == "dob":
        year = person2.strip()
        # make sure year is a number
        if not year.isdigit():
            return None, "Sorry, the birth year must be a number like 1990."
        new_fact = f"dob({person1},{year})."

    elif fact_type == "married":
        person2 = person2.strip().lower()
        new_fact = f"married({person1},{person2})."

    else:
        return None, "Sorry, I don't know how to save that type of fact."

    # Check duplicate
    if fact_exists(new_fact):
        return new_fact, f"I already know that! ({new_fact})"

    # Append to file
    with open(KB_FILE, 'a') as f:
        f.write("\n" + new_fact)

    return new_fact, None  # None = no error


# ─────────────────────────────────────────────
# QUERY HELPERS (same as A1)
# ─────────────────────────────────────────────
REVERSE_RELATIONS = {
    "child":      "parent",
    "grandchild": "grandparent",
}

def query_kb_multi(relation, person):
    try:
        q = f"{relation}(X,{person.lower()})"
        results = kb.query(pl.Expr(q))
        if not results or results == [{}]:
            return []
        return list({r['X'] for r in results if 'X' in r})
    except Exception:
        return []

def query_kb_single(relation, person):
    results = query_kb_multi(relation, person)
    return results[0] if results else None

def query_kb_dob(person):
    try:
        q = f"dob({person.lower()},X)"
        results = kb.query(pl.Expr(q))
        if results and 'X' in results[0]:
            return str(results[0]['X'])
        return None
    except Exception:
        return None

def query_kb_verify(relation, person2, person):
    try:
        q = f"{relation}({person2.lower()},{person.lower()})"
        results = kb.query(pl.Expr(q))
        return results not in ([], None, [{}])
    except Exception:
        return False

def query_kb_reverse(relation, person):
    prolog_rel = REVERSE_RELATIONS.get(relation)
    if not prolog_rel:
        return []
    try:
        q = f"{prolog_rel}({person.lower()},X)"
        results = kb.query(pl.Expr(q))
        if not results or results == [{}]:
            return []
        return list({r['X'] for r in results if 'X' in r})
    except Exception:
        return []

def show_all_facts():
    """Read and display all dynamic facts from the KB file."""
    facts = []
    found_marker = False
    with open(KB_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if 'DYNAMIC FACTS START HERE' in line:
                found_marker = True
                continue
            if found_marker and line and not line.startswith('%'):
                facts.append(line)
    if facts:
        return "Here are all the facts I know:\n  " + "\n  ".join(facts)
    else:
        return "I don't know any facts yet! Teach me some. Try: ALI IS A MALE"


# ─────────────────────────────────────────────
# BUILD QUERY RESPONSE
# ─────────────────────────────────────────────
RELATION_LABELS = {
    "father":          ("the father of",       "the father of"),
    "mother":          ("the mother of",       "the mother of"),
    "parent":          ("a parent of",         "parents of"),
    "child":           ("a child of",          "children of"),
    "son":             ("a son of",            "sons of"),
    "daughter":        ("a daughter of",       "daughters of"),
    "sibling":         ("a sibling of",        "siblings of"),
    "brother":         ("a brother of",        "brothers of"),
    "sister":          ("a sister of",         "sisters of"),
    "grandparent":     ("a grandparent of",    "grandparents of"),
    "grandfather":     ("the grandfather of",  "the grandfather of"),
    "grandmother":     ("the grandmother of",  "the grandmother of"),
    "grandchild":      ("a grandchild of",     "grandchildren of"),
    "uncle":           ("an uncle of",         "uncles of"),
    "aunt":            ("an aunt of",          "aunts of"),
    "nephew":          ("a nephew of",         "nephews of"),
    "niece":           ("a niece of",          "nieces of"),
    "cousin":          ("a cousin of",         "cousins of"),
    "spouse":          ("the spouse of",       "the spouse of"),
    "husband":         ("the husband of",      "the husband of"),
    "wife":            ("the wife of",         "the wife of"),
    "ancestor":        ("an ancestor of",      "ancestors of"),
    "descendant":      ("a descendant of",     "descendants of"),
    "great_grandparent": ("a great-grandparent of", "great-grandparents of"),
    "father_in_law":   ("the father-in-law of",  "the father-in-law of"),
    "mother_in_law":   ("the mother-in-law of",  "the mother-in-law of"),
    "son_in_law":      ("the son-in-law of",     "the son-in-law of"),
    "daughter_in_law": ("the daughter-in-law of","the daughter-in-law of"),
    "brother_in_law":  ("a brother-in-law of",   "brothers-in-law of"),
    "sister_in_law":   ("a sister-in-law of",    "sisters-in-law of"),
}

def build_query_response(relation, person, query_type, person2=None):
    labels = RELATION_LABELS.get(relation, (relation, relation))
    singular_label, plural_label = labels
    person_cap = person.capitalize()

    if query_type == "verify":
        p2_cap = person2.capitalize() if person2 else "?"
        is_true = query_kb_verify(relation, person2, person)
        if is_true:
            return f"Yes, {p2_cap} is {singular_label} {person_cap}."
        else:
            return f"No, {p2_cap} is not {singular_label} {person_cap}."

    if query_type == "dob":
        year = query_kb_dob(person)
        if year:
            return f"{person_cap} was born in {year}."
        else:
            return f"Sorry, I don't have the birth year of {person_cap} yet. Tell me: {person_cap} WAS BORN IN <year>"

    if relation in REVERSE_RELATIONS:
        names = query_kb_reverse(relation, person)
    elif query_type == "multi":
        names = query_kb_multi(relation, person)
        if not names and relation == "cousin":
            try:
                q = f"cousin({person.lower()},X)"
                results = kb.query(pl.Expr(q))
                if results and results != [{}]:
                    names = list({r['X'] for r in results if 'X' in r})
            except Exception:
                pass
    else:
        name = query_kb_single(relation, person)
        if name:
            return f"{name.capitalize()} is {singular_label} {person_cap}."
        else:
            return f"Sorry, I don't know {singular_label} {person_cap} yet. Teach me first!"

    if not names:
        return f"Sorry, I don't know anyone who is {singular_label} {person_cap} yet. Teach me first!"

    names_cap = [n.capitalize() for n in sorted(set(names))]
    if len(names_cap) == 1:
        return f"{names_cap[0]} is {singular_label} {person_cap}."
    else:
        joined = ", ".join(names_cap[:-1]) + " and " + names_cap[-1]
        return f"{joined} are {plural_label} {person_cap}."


# ─────────────────────────────────────────────
# MAIN CHAT LOOP
# ─────────────────────────────────────────────
def chat():
    global kb
    print("\n" + "=" * 60)
    print("  Family Chatbot A2  —  type 'quit' to stop")
    print("=" * 60)
    print("  Teach me: ALI IS A MALE")
    print("  Teach me: TARIQ IS PARENT OF ALI")
    print("  Teach me: ALI WAS BORN IN 1975")
    print("  Teach me: ALI IS MARRIED TO AYESHA")
    print("  Query:    WHO IS THE FATHER OF ALI")
    print("  Other:    SHOW FACTS")
    print("=" * 60 + "\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Bot: Goodbye! All facts have been saved to the knowledge base.")
            break

        # Clear old predicates
        bot.setPredicate("action",     "") #
        bot.setPredicate("fact_type",  "")
        bot.setPredicate("person1",    "")
        bot.setPredicate("person2",    "")
        bot.setPredicate("relation",   "")
        bot.setPredicate("person",     "")
        bot.setPredicate("query_type", "")

        # Get AIML response
        aiml_response = bot.respond(user_input)

        action     = bot.getPredicate("action").strip().lower()
        fact_type  = bot.getPredicate("fact_type").strip().lower()
        person1    = bot.getPredicate("person1").strip()
        person2    = bot.getPredicate("person2").strip()
        relation   = bot.getPredicate("relation").strip().lower()
        person     = bot.getPredicate("person").strip().lower()
        query_type = bot.getPredicate("query_type").strip().lower()

        # ── SHOW FACTS ───────────────────────────────────────────
        if action == "show_facts":
            print(f"Bot: {show_all_facts()}\n")

        # ── ADD FACT ─────────────────────────────────────────────
        elif action == "add_fact" and fact_type and person1:
            saved_fact, error = save_fact_to_file(fact_type, person1, person2 if person2 else None)
            if error:
                print(f"Bot: {error}\n")
            else:
                # Reload KB so new fact is immediately queryable
                kb = load_kb()
                print(f"Bot: ✅ Saved! Added '{saved_fact}' to the knowledge base.\n")

        # ── QUERY ────────────────────────────────────────────────
        elif action == "query" and relation and person:
            response = build_query_response(relation, person, query_type,
                                            person2 if person2 else None)
            print(f"Bot: {response}\n")

        # ── FALLBACK (greetings, unknown) ─────────────────────────
        else:
            print(f"Bot: {aiml_response}\n")


if __name__ == "__main__":
    chat()
