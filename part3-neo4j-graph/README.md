# Unit Project 3 — Family Chatbot on Neo4j

An AIML + Python chatbot whose knowledge lives in a **Neo4j graph database**
(replacing the Prolog knowledge base from Assignments 1 & 2).

## Files
| File | What it does |
|------|--------------|
| `main_a3.py` | The chatbot. Run this to chat. |
| `graph_kb.py` | The Neo4j layer — connection + all graph queries. **Edit your password here.** |
| `chat_a3.aiml` | AIML patterns (natural-language interface). |
| `seed_sample_data.py` | Loads the sample family into Neo4j. Run once first. |
| `self_check.py` | Runs many queries and prints PASS/FAIL. Proof it works. |
| `requirements.txt` | Python libraries needed. |

## Graph model (schema)
- **Node:** `(:Person {name, gender, dob})` — one node per person.
- **Relationship:** `(parent)-[:PARENT_OF]->(child)`
- **Relationship:** `(husband)-[:MARRIED_TO]->(wife)`

How the 5 fact types map to the graph:
| Prolog fact | Graph representation |
|-------------|----------------------|
| `male(ali).` | Person node, `gender = 'male'` |
| `female(ayesha).` | Person node, `gender = 'female'` |
| `parent(tariq, ali).` | `(tariq)-[:PARENT_OF]->(ali)` |
| `dob(ali, 1975).` | `ali.dob = 1975` |
| `married(ali, ayesha).` | `(ali)-[:MARRIED_TO]->(ayesha)` |

Derived relations (father, cousin, grandparent, ancestor, …) are **Cypher
graph traversals** instead of Prolog rules.

## How to run
1. Start your database in **Neo4j Desktop** (green "Active" dot).
2. In `graph_kb.py`, set `NEO4J_PASSWORD` to your database password.
3. Install libraries:  `pip install -r requirements.txt`
4. Load the sample family:  `python seed_sample_data.py`
5. (Optional) Prove it works:  `python self_check.py`
6. Chat:  `python main_a3.py`

## Things to try in the chat
**Teach facts**
```
ALI IS A MALE
TARIQ IS PARENT OF ALI
ALI WAS BORN IN 1975
ALI IS MARRIED TO AYESHA
```
**Ask questions (retrieval + traversal)**
```
WHO IS THE FATHER OF ALI
WHO ARE THE COUSINS OF HAMZA
WHO IS THE GRANDFATHER OF IBRAHIM
WHO ARE THE ANCESTORS OF IBRAHIM
WHEN WAS ALI BORN
IS TARIQ THE GRANDFATHER OF HAMZA
```
**Graph analysis**
```
SHOW GRAPH STATS
SHOW SCHEMA
WHO IS THE MOST CONNECTED PERSON
```
**Knowledge discovery / inference**
```
HOW ARE ALI AND OMAR RELATED
WHAT ARE THE COMMON ANCESTORS OF HAMZA AND OMAR
WHO MIGHT BE MARRIED
```
> Tip for the "WHO MIGHT BE MARRIED" demo: teach a new co-parent first, e.g.
> `SARA IS PARENT OF OMAR` — now Sara and Ahmad share a child but have no
> marriage on record, so the bot will suggest it.

## See the graph visually (great for your report screenshots)
In Neo4j Browser (open from Neo4j Desktop), run:
```cypher
MATCH (n)-[r]->(m) RETURN n, r, m
```
