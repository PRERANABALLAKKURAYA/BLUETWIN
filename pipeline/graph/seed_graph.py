"""Seed the Neo4j ecological knowledge graph.
Every edge carries a `reference` and `verified: false`. These are starting points taken from well-known
literature; CHECK each reference yourself and set verified=true once confirmed (see docs/RUNBOOK.md)."""
import os
from neo4j import GraphDatabase

URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
AUTH = (os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "bluetwin-dev"))
H17 = "Hughes et al. 2017, Nature 543:373-377"
HG07 = "Hoegh-Guldberg et al. 2007, Science 318:1737-1742"
H03 = "Hughes et al. 2003, Science 301:929-933"
B11 = "Burke et al. 2011, Reefs at Risk Revisited (WRI)"

NODES = [
    ("Ocean warming", "Threat", "Rising sea surface temperature"), ("Ocean acidification", "Threat", "Falling seawater pH"),
    ("Overfishing", "Threat", "Fishing above sustainable levels"), ("Nutrient pollution", "Threat", "Excess nitrogen and phosphorus runoff"),
    ("Coastal development", "Threat", "Dredging, reclamation and construction"),
    ("Coral bleaching", "Process", "Loss of symbiotic algae from corals under heat stress"),
    ("Reduced calcification", "Process", "Slower skeleton growth in calcifying organisms"),
    ("Herbivore decline", "Process", "Fewer grazing fish and urchins"), ("Macroalgal overgrowth", "Process", "Algae overgrow corals"),
    ("Sedimentation", "Process", "Fine sediment smothers reef"), ("Algal blooms", "Process", "Nutrient-driven algae growth"),
    ("Coral mortality", "Impact", "Death of coral colonies"), ("Habitat degradation", "Impact", "Loss of reef structure"),
    ("Reduced reef fish abundance", "Impact", "Fewer reef-associated fish"), ("Reduced coral recruitment", "Impact", "Fewer new corals settle"),
    ("Marine protected areas", "Intervention", "Areas with restricted extraction"), ("Fishing restrictions", "Intervention", "Catch limits and gear rules"),
    ("Coral restoration", "Intervention", "Active coral planting and reef repair"),
    ("Branching corals", "Habitat", "Fast-growing, heat-sensitive reef builders"), ("Parrotfish", "Species", "Herbivorous reef fish"),
]
EDGES = [
    ("Ocean warming", "CAUSES", "Coral bleaching", H17), ("Coral bleaching", "CAUSES", "Coral mortality", H17),
    ("Coral mortality", "CAUSES", "Habitat degradation", B11), ("Habitat degradation", "REDUCES", "Reduced reef fish abundance", B11),
    ("Ocean acidification", "CAUSES", "Reduced calcification", HG07), ("Reduced calcification", "CAUSES", "Habitat degradation", HG07),
    ("Overfishing", "CAUSES", "Herbivore decline", H03), ("Herbivore decline", "CAUSES", "Macroalgal overgrowth", H03),
    ("Macroalgal overgrowth", "CAUSES", "Reduced coral recruitment", H03), ("Nutrient pollution", "CAUSES", "Algal blooms", B11),
    ("Algal blooms", "CAUSES", "Macroalgal overgrowth", B11), ("Coastal development", "CAUSES", "Sedimentation", B11),
    ("Sedimentation", "CAUSES", "Coral mortality", B11), ("Marine protected areas", "REDUCES", "Overfishing", B11),
    ("Fishing restrictions", "REDUCES", "Overfishing", H03), ("Coral restoration", "REDUCES", "Habitat degradation", B11),
    ("Coral bleaching", "REDUCES", "Branching corals", H17), ("Herbivore decline", "REDUCES", "Parrotfish", H03),
]


def main():
    with GraphDatabase.driver(URI, auth=AUTH) as d, d.session() as s:
        s.run("CREATE CONSTRAINT entity_name IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE")
        for name, typ, desc in NODES:
            s.run("MERGE (e:Entity {name:$n}) SET e.type=$t, e.description=$d", n=name, t=typ, d=desc)
        for a, rel, b, ref in EDGES:
            s.run(f"MATCH (a:Entity {{name:$a}}), (b:Entity {{name:$b}}) MERGE (a)-[r:{rel}]->(b) "
                  "SET r.reference=$ref, r.verified=false", a=a, b=b, ref=ref)
    print(f"seeded {len(NODES)} nodes and {len(EDGES)} edges (all verified=false)")


if __name__ == "__main__":
    main()
