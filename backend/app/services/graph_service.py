from neo4j import GraphDatabase
from ..config import settings

_driver = None


def driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password))
    return _driver


def subgraph(limit: int = 300) -> dict:
    with driver().session() as s:
        rows = s.run("MATCH (a:Entity)-[r]->(b:Entity) RETURN a, type(r) AS t, r, b LIMIT $limit", limit=limit)
        nodes, links = {}, []
        for row in rows:
            for n in (row["a"], row["b"]):
                nodes[n["name"]] = {"id": n["name"], "type": n["type"], "description": n.get("description", "")}
            links.append({"source": row["a"]["name"], "target": row["b"]["name"], "type": row["t"],
                          "reference": row["r"].get("reference"), "verified": row["r"].get("verified", False)})
    if not nodes:
        raise RuntimeError("empty graph")
    return {"nodes": list(nodes.values()), "links": links}


def chains(start: str, max_depth: int = 4) -> list[dict]:
    depth = int(max_depth)
    q = f"""MATCH p=(a:Entity {{name:$name}})-[:CAUSES|REDUCES|DRIVES*1..{depth}]->(b:Entity)
            RETURN [n IN nodes(p) | n.name] AS path,
                   [r IN relationships(p) | {{type: type(r), reference: r.reference, verified: r.verified}}] AS edges
            ORDER BY length(p) DESC LIMIT 25"""
    with driver().session() as s:
        return [dict(r) for r in s.run(q, name=start)]
