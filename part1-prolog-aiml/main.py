"""
Family Chatbot — integrates pytholog (Prolog KB) + python-aiml (AIML chatbot)
Run: python main.py
"""

import os
import pytholog as pl
from aiml import Kernel

# ─────────────────────────────────────────────
# PATHS  (adjust if your files are elsewhere)
# ─────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
KB_FILE    = os.path.join(BASE_DIR, "family_kb.pl")
AIML_FILE  = os.path.join(BASE_DIR, "chat.aiml")


# ─────────────────────────────────────────────
# LOAD KNOWLEDGE BASE
# ─────────────────────────────────────────────
kb = pl.KnowledgeBase("family_kb")
kb.from_file(KB_FILE)
print("✅  Prolog KB loaded.")

bot = Kernel()
bot.learn(AIML_FILE)
print("✅  AIML bot loaded.\n")


# ─────────────────────────────────────────────
# HELPER: query Prolog and return list of names
# ─────────────────────────────────────────────

def query_kb_multi(relation, person):
    """Return ALL results (list) for relation(X, person)."""
    try:
        q = f"{relation}(X,{person.lower()})"
        results = kb.query(pl.Expr(q))
        if results == [] or results is None or results == [{}]:
            return []
        return list({r['X'] for r in results if 'X' in r})
    except Exception:
        return []


def query_kb_single(relation, person):
    """Return FIRST result for relation(X, person)."""
    results = query_kb_multi(relation, person)
    return results[0] if results else None


def query_kb_dob(person):
    """Return birth year for dob(person, Y)."""
    try:
        q = f"dob({person.lower()},X)"
        results = kb.query(pl.Expr(q))
        if results and 'X' in results[0]:
            return str(results[0]['X'])
        return None
    except Exception:
        return None


def query_kb_verify(relation, person2, person):
    """Check if relation(person2, person) is true."""
    try:
        q = f"{relation}({person2.lower()},{person.lower()})"
        results = kb.query(pl.Expr(q))
        return results not in ([], None, [{}])
    except Exception:
        return False


# ─────────────────────────────────────────────
# REVERSE QUERY: for relations like child, grandchild
# that are stored differently in Prolog
# ─────────────────────────────────────────────

REVERSE_RELATIONS = {
    "child":       "parent",        # child(X, parent) → parent(parent, X)
    "grandchild":  "grandparent",   # grandchild(X, gp) → grandparent(gp, X)
}

def query_kb_reverse(relation, person):
    """For child/grandchild: query parent(person, X)."""
    prolog_rel = REVERSE_RELATIONS.get(relation)
    if not prolog_rel:
        return []
    try:
        q = f"{prolog_rel}({person.lower()},X)"
        results = kb.query(pl.Expr(q))
        if results == [] or results is None or results == [{}]:
            return []
        return list({r['X'] for r in results if 'X' in r})
    except Exception:
        return []


# ─────────────────────────────────────────────
# BUILD A NATURAL LANGUAGE RESPONSE
# ─────────────────────────────────────────────

RELATION_LABELS = {
    "father":          ("the father of",      "the father of"),
    "mother":          ("the mother of",      "the mother of"),
    "parent":          ("a parent of",        "parents of"),
    "child":           ("a child of",         "children of"),
    "son":             ("a son of",           "sons of"),
    "daughter":        ("a daughter of",      "daughters of"),
    "sibling":         ("a sibling of",       "siblings of"),
    "brother":         ("a brother of",       "brothers of"),
    "sister":          ("a sister of",        "sisters of"),
    "grandparent":     ("a grandparent of",   "grandparents of"),
    "grandfather":     ("the grandfather of", "the grandfather of"),
    "grandmother":     ("the grandmother of", "the grandmother of"),
    "grandchild":      ("a grandchild of",    "grandchildren of"),
    "uncle":           ("an uncle of",        "uncles of"),
    "aunt":            ("an aunt of",         "aunts of"),
    "nephew":          ("a nephew of",        "nephews of"),
    "niece":           ("a niece of",         "nieces of"),
    "cousin":          ("a cousin of",        "cousins of"),
    "spouse":          ("the spouse of",      "the spouse of"),
    "husband":         ("the husband of",     "the husband of"),
    "wife":            ("the wife of",        "the wife of"),
    "ancestor":        ("an ancestor of",     "ancestors of"),
    "descendant":      ("a descendant of",    "descendants of"),
    "great_grandparent": ("a great-grandparent of", "great-grandparents of"),
    "father_in_law":   ("the father-in-law of",  "the father-in-law of"),
    "mother_in_law":   ("the mother-in-law of",  "the mother-in-law of"),
    "son_in_law":      ("the son-in-law of",     "the son-in-law of"),
    "daughter_in_law": ("the daughter-in-law of","the daughter-in-law of"),
    "brother_in_law":  ("a brother-in-law of",   "brothers-in-law of"),
    "sister_in_law":   ("a sister-in-law of",    "sisters-in-law of"),
    "older_than":      ("older than",            "older than"),
}


def build_response(relation, person, query_type, person2=None):
    """Build a friendly English response."""
    labels = RELATION_LABELS.get(relation, (relation, relation))
    singular_label, plural_label = labels
    person_cap = person.capitalize()

    # ── Verification query ──────────────────────────────────────
    if query_type == "verify":
        p2_cap = person2.capitalize() if person2 else "?"
        is_true = query_kb_verify(relation, person2, person)
        if is_true:
            return f"Yes, {p2_cap} is {singular_label} {person_cap}."
        else:
            return f"No, {p2_cap} is not {singular_label} {person_cap}."

    # ── Date of birth ────────────────────────────────────────────
    if query_type == "dob":
        year = query_kb_dob(person)
        if year:
            return f"{person_cap} was born in {year}."
        else:
            return f"Sorry, I don't have the birth year of {person_cap}."

    # ── Reverse relations (child, grandchild) ────────────────────
    if relation in REVERSE_RELATIONS:
        names = query_kb_reverse(relation, person)
    elif query_type == "multi":
        # cousin needs both args: cousin(X, person) — try direct first
        names = query_kb_multi(relation, person)
        # if empty, also try cousin(person, X) reversed
        if not names and relation == "cousin":
            try:
                q = f"cousin({person.lower()},X)"
                results = kb.query(pl.Expr(q))
                if results and results != [{}]:
                    names = list({r['X'] for r in results if 'X' in r})
            except Exception:
                pass
    else:  # single
        name = query_kb_single(relation, person)
        if name:
            return f"{name.capitalize()} is {singular_label} {person_cap}."
        else:
            return f"Sorry, I couldn't find {singular_label} {person_cap}."

    # ── Format list response ─────────────────────────────────────
    if not names:
        return f"Sorry, I couldn't find anyone who is {singular_label} {person_cap}."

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
    print("=" * 55)
    print("  Family Chatbot  —  type 'quit' or 'exit' to stop")
    print("=" * 55)
    print("  Example: WHO IS THE FATHER OF HAMZA")
    print("  Example: WHO ARE THE CHILDREN OF ALI")
    print("  Example: WHEN WAS AYESHA BORN")
    print("  Example: IS TARIQ THE GRANDFATHER OF HAMZA")
    print("=" * 55 + "\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Bot: Goodbye! Have a great day!")
            break

        # ── Clear old predicates so they don't bleed into next query
        bot.setPredicate("relation",   "")
        bot.setPredicate("person",     "")
        bot.setPredicate("person2",    "")
        bot.setPredicate("query_type", "")

        # ── Pass input to AIML bot (sets predicates) ─────────────
        aiml_response = bot.respond(user_input)

        relation   = bot.getPredicate("relation").strip().lower()
        person     = bot.getPredicate("person").strip().lower()
        person2    = bot.getPredicate("person2").strip().lower()
        query_type = bot.getPredicate("query_type").strip().lower()

        # ── If AIML recognised a known pattern ───────────────────
        if relation and person:
            response = build_response(relation, person, query_type,
                                      person2 if person2 else None)
        else:
            response = aiml_response

        print(f"Bot: {response}\n")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    chat()
