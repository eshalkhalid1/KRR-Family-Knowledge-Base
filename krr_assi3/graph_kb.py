"""
graph_kb.py  —  Unit Project 3
=========================================================
The Neo4j layer of the chatbot.

    GRAPH MODEL
    -----------
    (:Person {name, gender, dob})           <-- one node per person
    (parent)-[:PARENT_OF]->(child)          <-- family tree edges
    (husband)-[:MARRIED_TO]->(wife)         <-- marriage edges

    male(ali).            ->  a :Person node with gender = 'male'
    female(ayesha).       ->  a :Person node with gender = 'female'
    parent(tariq, ali).   ->  (tariq)-[:PARENT_OF]->(ali)
    dob(ali, 1975).       ->  ali.dob = 1975
    married(ali, ayesha). ->  (ali)-[:MARRIED_TO]->(ayesha)

Every "rule" from the Prolog version (father, cousin, grandparent, ...)
becomes a Cypher graph query in this file.
"""

from neo4j import GraphDatabase

NEO4J_URI      = "bolt://localhost:7687"
NEO4J_USER     = "neo4j"
NEO4J_PASSWORD = "password123"

RELATION_CYPHER = {
    "father":   "MATCH (x:Person {gender:'male'})-[:PARENT_OF]->(:Person {name:$p})   RETURN DISTINCT x.name AS name",
    "mother":   "MATCH (x:Person {gender:'female'})-[:PARENT_OF]->(:Person {name:$p}) RETURN DISTINCT x.name AS name",
    "parent":   "MATCH (x:Person)-[:PARENT_OF]->(:Person {name:$p})                   RETURN DISTINCT x.name AS name",
    "child":    "MATCH (:Person {name:$p})-[:PARENT_OF]->(x:Person)                    RETURN DISTINCT x.name AS name",
    "son":      "MATCH (:Person {name:$p})-[:PARENT_OF]->(x:Person {gender:'male'})    RETURN DISTINCT x.name AS name",
    "daughter": "MATCH (:Person {name:$p})-[:PARENT_OF]->(x:Person {gender:'female'})  RETURN DISTINCT x.name AS name",

    "sibling":  "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person) "
                "WHERE x.name <> $p RETURN DISTINCT x.name AS name",
    "brother":  "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person {gender:'male'}) "
                "WHERE x.name <> $p RETURN DISTINCT x.name AS name",
    "sister":   "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person {gender:'female'}) "
                "WHERE x.name <> $p RETURN DISTINCT x.name AS name",

    "grandparent":    "MATCH (x:Person)-[:PARENT_OF]->(:Person)-[:PARENT_OF]->(:Person {name:$p})                   RETURN DISTINCT x.name AS name",
    "grandfather":    "MATCH (x:Person {gender:'male'})-[:PARENT_OF]->(:Person)-[:PARENT_OF]->(:Person {name:$p})   RETURN DISTINCT x.name AS name",
    "grandmother":    "MATCH (x:Person {gender:'female'})-[:PARENT_OF]->(:Person)-[:PARENT_OF]->(:Person {name:$p}) RETURN DISTINCT x.name AS name",
    "grandchild":     "MATCH (:Person {name:$p})-[:PARENT_OF]->(:Person)-[:PARENT_OF]->(x:Person)                   RETURN DISTINCT x.name AS name",
    "grandson":       "MATCH (:Person {name:$p})-[:PARENT_OF]->(:Person)-[:PARENT_OF]->(x:Person {gender:'male'})   RETURN DISTINCT x.name AS name",
    "granddaughter":  "MATCH (:Person {name:$p})-[:PARENT_OF]->(:Person)-[:PARENT_OF]->(x:Person {gender:'female'}) RETURN DISTINCT x.name AS name",

    "uncle":  "MATCH (:Person {name:$p})<-[:PARENT_OF]-(par:Person)<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person {gender:'male'}) "
              "WHERE x.name <> par.name RETURN DISTINCT x.name AS name",
    "aunt":   "MATCH (:Person {name:$p})<-[:PARENT_OF]-(par:Person)<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person {gender:'female'}) "
              "WHERE x.name <> par.name RETURN DISTINCT x.name AS name",
    "nephew": "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(sib:Person)-[:PARENT_OF]->(x:Person {gender:'male'}) "
              "WHERE sib.name <> $p RETURN DISTINCT x.name AS name",
    "niece":  "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(sib:Person)-[:PARENT_OF]->(x:Person {gender:'female'}) "
              "WHERE sib.name <> $p RETURN DISTINCT x.name AS name",

    "cousin": "MATCH (:Person {name:$p})<-[:PARENT_OF]-(pary:Person)<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(parx:Person)-[:PARENT_OF]->(x:Person) "
              "WHERE pary.name <> parx.name RETURN DISTINCT x.name AS name",

    "spouse":  "MATCH (:Person {name:$p})-[:MARRIED_TO]-(x:Person)                    RETURN DISTINCT x.name AS name",
    "husband": "MATCH (:Person {name:$p})-[:MARRIED_TO]-(x:Person {gender:'male'})    RETURN DISTINCT x.name AS name",
    "wife":    "MATCH (:Person {name:$p})-[:MARRIED_TO]-(x:Person {gender:'female'})  RETURN DISTINCT x.name AS name",

    "ancestor":   "MATCH (x:Person)-[:PARENT_OF*1..]->(:Person {name:$p})  RETURN DISTINCT x.name AS name",
    "descendant": "MATCH (:Person {name:$p})-[:PARENT_OF*1..]->(x:Person)  RETURN DISTINCT x.name AS name",

    "great_grandparent":  "MATCH (x:Person)-[:PARENT_OF*3..3]->(:Person {name:$p})                  RETURN DISTINCT x.name AS name",
    "great_grandfather":  "MATCH (x:Person {gender:'male'})-[:PARENT_OF*3..3]->(:Person {name:$p})  RETURN DISTINCT x.name AS name",
    "great_grandmother":  "MATCH (x:Person {gender:'female'})-[:PARENT_OF*3..3]->(:Person {name:$p})RETURN DISTINCT x.name AS name",

    "father_in_law":   "MATCH (:Person {name:$p})-[:MARRIED_TO]-(sp:Person)<-[:PARENT_OF]-(x:Person {gender:'male'})   RETURN DISTINCT x.name AS name",
    "mother_in_law":   "MATCH (:Person {name:$p})-[:MARRIED_TO]-(sp:Person)<-[:PARENT_OF]-(x:Person {gender:'female'}) RETURN DISTINCT x.name AS name",
    "son_in_law":      "MATCH (:Person {name:$p})-[:PARENT_OF]->(ch:Person)-[:MARRIED_TO]-(x:Person {gender:'male'})   RETURN DISTINCT x.name AS name",
    "daughter_in_law": "MATCH (:Person {name:$p})-[:PARENT_OF]->(ch:Person)-[:MARRIED_TO]-(x:Person {gender:'female'}) RETURN DISTINCT x.name AS name",
    "brother_in_law":
        "MATCH (:Person {name:$p})-[:MARRIED_TO]-(sp:Person)<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person {gender:'male'}) "
        "WHERE x.name <> sp.name RETURN DISTINCT x.name AS name "
        "UNION "
        "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(sib:Person)-[:MARRIED_TO]-(x:Person {gender:'male'}) "
        "WHERE sib.name <> $p RETURN DISTINCT x.name AS name",
    "sister_in_law":
        "MATCH (:Person {name:$p})-[:MARRIED_TO]-(sp:Person)<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(x:Person {gender:'female'}) "
        "WHERE x.name <> sp.name RETURN DISTINCT x.name AS name "
        "UNION "
        "MATCH (:Person {name:$p})<-[:PARENT_OF]-(:Person)-[:PARENT_OF]->(sib:Person)-[:MARRIED_TO]-(x:Person {gender:'female'}) "
        "WHERE sib.name <> $p RETURN DISTINCT x.name AS name",

    # ---- friendship ----
    "friend": "MATCH (:Person {name:$p})-[:FRIEND_OF]-(x:Person) RETURN DISTINCT x.name AS name",
}


class FamilyGraphKB:

    def __init__(self, uri=NEO4J_URI, user=NEO4J_USER, password=NEO4J_PASSWORD):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def _read(self, cypher, **params):
        with self.driver.session() as session:
            return [r.data() for r in session.run(cypher, **params)]

    def _write(self, cypher, **params):
        with self.driver.session() as session:
            session.run(cypher, **params)

    # --------------------------------------------------
    #  STORE KNOWLEDGE
    # --------------------------------------------------
    def add_gender(self, name, gender):
        self._write(
            "MERGE (p:Person {name:$name}) SET p.gender = $gender",
            name=name, gender=gender,
        )
        self.update_family_relationships()

    def add_parent(self, parent, child):
        self._write(
            "MERGE (a:Person {name:$parent}) "
            "MERGE (b:Person {name:$child}) "
            "MERGE (a)-[:PARENT_OF]->(b)",
            parent=parent, child=child,
        )
        self.update_family_relationships()

    def add_dob(self, name, year):
        self._write(
            "MERGE (p:Person {name:$name}) SET p.dob = $year",
            name=name, year=int(year),
        )

    def add_married(self, a, b):
        self._write(
            "MERGE (x:Person {name:$a}) "
            "MERGE (y:Person {name:$b}) "
            "MERGE (x)-[:MARRIED_TO]->(y)",
            a=a, b=b,
        )
        self.update_family_relationships()

    def add_friend(self, a, b):
        self._write(
            "MERGE (x:Person {name:$a}) "
            "MERGE (y:Person {name:$b}) "
            "MERGE (x)-[:FRIEND_OF]-(y)",
            a=a, b=b,
        )

    def fact_exists_gender(self, name, gender):
        rows = self._read(
            "MATCH (p:Person {name:$name}) WHERE p.gender = $gender RETURN p.name AS n",
            name=name, gender=gender,
        )
        return len(rows) > 0

    # --------------------------------------------------
    #  RETRIEVE KNOWLEDGE
    # --------------------------------------------------
    def get_relation(self, relation, person):
        cypher = RELATION_CYPHER.get(relation)
        if cypher is None:
            return []
        rows = self._read(cypher, p=person.lower())
        return sorted({row["name"] for row in rows if row.get("name")})

    def get_dob(self, person):
        rows = self._read(
            "MATCH (x:Person {name:$p}) RETURN x.dob AS dob", p=person.lower()
        )
        if rows and rows[0].get("dob") is not None:
            return str(rows[0]["dob"])
        return None

    # --------------------------------------------------
    #  SHOW ALL FACTS
    # --------------------------------------------------
    def all_facts(self):
        facts = []
        for r in self._read("MATCH (p:Person) WHERE p.gender IS NOT NULL "
                            "RETURN p.name AS n, p.gender AS g ORDER BY n"):
            facts.append(f"{r['g']}({r['n']}).")
        for r in self._read("MATCH (a:Person)-[:PARENT_OF]->(b:Person) "
                            "RETURN a.name AS a, b.name AS b ORDER BY a, b"):
            facts.append(f"parent({r['a']}, {r['b']}).")
        for r in self._read("MATCH (a:Person)-[:MARRIED_TO]->(b:Person) "
                            "RETURN a.name AS a, b.name AS b ORDER BY a"):
            facts.append(f"married({r['a']}, {r['b']}).")
        for r in self._read("MATCH (p:Person) WHERE p.dob IS NOT NULL "
                            "RETURN p.name AS n, p.dob AS d ORDER BY n"):
            facts.append(f"dob({r['n']}, {r['d']}).")
        return facts

    # --------------------------------------------------
    #  GRAPH ANALYSIS
    # --------------------------------------------------
    def stats(self):
        people  = self._read("MATCH (p:Person) RETURN count(p) AS c")[0]["c"]
        parent  = self._read("MATCH ()-[r:PARENT_OF]->() RETURN count(r) AS c")[0]["c"]
        married = self._read("MATCH ()-[r:MARRIED_TO]->() RETURN count(r) AS c")[0]["c"]
        males   = self._read("MATCH (p:Person {gender:'male'}) RETURN count(p) AS c")[0]["c"]
        females = self._read("MATCH (p:Person {gender:'female'}) RETURN count(p) AS c")[0]["c"]
        return {"people": people, "parent_of": parent, "married_to": married,
                "males": males, "females": females}

    def schema_info(self):
        labels = [r["label"] for r in self._read("CALL db.labels() YIELD label RETURN label")]
        rels   = [r["relationshipType"] for r in
                  self._read("CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType")]
        props  = [r["propertyKey"] for r in
                  self._read("CALL db.propertyKeys() YIELD propertyKey RETURN propertyKey")]
        return {"labels": labels, "relationships": rels, "properties": props}

    def most_connected(self):
        rows = self._read(
            "MATCH (p:Person) OPTIONAL MATCH (p)-[r]-() "
            "RETURN p.name AS name, count(r) AS degree ORDER BY degree DESC, name LIMIT 1"
        )
        if rows:
            return rows[0]["name"], rows[0]["degree"]
        return None, 0

    # --------------------------------------------------
    #  INFERENCE / KNOWLEDGE DISCOVERY
    # --------------------------------------------------
    def common_ancestors(self, a, b):
        rows = self._read(
            "MATCH (x:Person)-[:PARENT_OF*1..]->(:Person {name:$a}) "
            "MATCH (x)-[:PARENT_OF*1..]->(:Person {name:$b}) "
            "RETURN DISTINCT x.name AS name", a=a.lower(), b=b.lower(),
        )
        return sorted({r["name"] for r in rows})

    def relationship_path(self, a, b):
        """
        Shortest chain of family links between two people.
        Returns (names, length, steps) where steps is a list of
        human-readable sentences describing each link.
        Checks actual direction of each relationship in Neo4j.
        """
        rows = self._read(
            "MATCH (a:Person {name:$a}), (b:Person {name:$b}) "
            "MATCH p = shortestPath((a)-[:PARENT_OF|MARRIED_TO*..12]-(b)) "
            "RETURN [n IN nodes(p) | n.name] AS names, "
            "       length(p) AS len",
            a=a.lower(), b=b.lower(),
        )
        if not rows:
            return None, None, None

        names  = rows[0]["names"]
        length = rows[0]["len"]

        # For each pair of nodes in the path, check the ACTUAL direction
        steps = []
        for i in range(len(names) - 1):
            na = names[i].lower()
            nb = names[i + 1].lower()

            # Check if na -> nb (PARENT_OF)
            r1 = self._read(
                "MATCH (a:Person {name:$a})-[r:PARENT_OF]->(b:Person {name:$b}) RETURN type(r) AS t",
                a=na, b=nb
            )
            if r1:
                steps.append(f"{na.capitalize()} is parent of {nb.capitalize()}")
                continue

            # Check if nb -> na (PARENT_OF, reversed)
            r2 = self._read(
                "MATCH (a:Person {name:$a})-[r:PARENT_OF]->(b:Person {name:$b}) RETURN type(r) AS t",
                a=nb, b=na
            )
            if r2:
                steps.append(f"{nb.capitalize()} is parent of {na.capitalize()}")
                continue

            # Check if na - nb (MARRIED_TO)
            r3 = self._read(
                "MATCH (a:Person {name:$a})-[r:MARRIED_TO]-(b:Person {name:$b}) RETURN type(r) AS t",
                a=na, b=nb
            )
            if r3:
                steps.append(f"{na.capitalize()} is married to {nb.capitalize()}")
                continue

            # Check if na - nb (FRIEND_OF)
            r4 = self._read(
                "MATCH (a:Person {name:$a})-[r:FRIEND_OF]-(b:Person {name:$b}) RETURN type(r) AS t",
                a=na, b=nb
            )
            if r4:
                steps.append(f"{na.capitalize()} is a friend of {nb.capitalize()}")
                continue

            steps.append(f"{na.capitalize()} is related to {nb.capitalize()}")

        return names, length, steps

    def suggest_marriages(self):
        rows = self._read(
            "MATCH (a:Person)-[:PARENT_OF]->(c:Person)<-[:PARENT_OF]-(b:Person) "
            "WHERE a.name < b.name AND NOT (a)-[:MARRIED_TO]-(b) "
            "RETURN DISTINCT a.name AS a, b.name AS b, c.name AS child"
        )
        return [(r["a"], r["b"], r["child"]) for r in rows]

    def update_family_relationships(self):
        with self.driver.session() as session:
            session.run("""
            MATCH ()-[r:CHILD_OF|SON_OF|DAUGHTER_OF|SIBLING_OF|BROTHER_OF|SISTER_OF]->()
            DELETE r
            """)
            session.run("""
            MATCH (p:Person)-[:PARENT_OF]->(c:Person)
            MERGE (c)-[:CHILD_OF]->(p)
            """)
            session.run("""
            MATCH (p:Person)-[:PARENT_OF]->(c:Person {gender:'male'})
            MERGE (c)-[:SON_OF]->(p)
            """)
            session.run("""
            MATCH (p:Person)-[:PARENT_OF]->(c:Person {gender:'female'})
            MERGE (c)-[:DAUGHTER_OF]->(p)
            """)
            session.run("""
            MATCH (parent:Person)-[:PARENT_OF]->(a:Person)
            MATCH (parent)-[:PARENT_OF]->(b:Person)
            WHERE a <> b
            MERGE (a)-[:SIBLING_OF]->(b)
            """)
            session.run("""
            MATCH (parent:Person)-[:PARENT_OF]->(bro:Person {gender:'male'})
            MATCH (parent)-[:PARENT_OF]->(sib:Person)
            WHERE bro <> sib
            MERGE (bro)-[:BROTHER_OF]->(sib)
            """)
            session.run("""
            MATCH (parent:Person)-[:PARENT_OF]->(sis:Person {gender:'female'})
            MATCH (parent)-[:PARENT_OF]->(sib:Person)
            WHERE sis <> sib
            MERGE (sis)-[:SISTER_OF]->(sib)
            """)
