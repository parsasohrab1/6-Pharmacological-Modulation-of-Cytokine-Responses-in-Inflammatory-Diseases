"""Optional Redis, Neo4j, and an OpenAI-compatible paraphrase."""

from __future__ import annotations

import logging

import httpx

from app.config import Settings
from app.pharma.catalog import DRUGS

log = logging.getLogger("pharmacytosim.infra")


class Cache:
    def __init__(self, url: str | None):
        self.url = url
        self.backend = "disabled"
        self._client = None
        if not url:
            return
        try:
            import redis

            client = redis.Redis.from_url(url, socket_connect_timeout=0.6, socket_timeout=0.6)
            client.ping()
            self._client = client
            self.backend = "redis"
        except Exception as exc:  # noqa: BLE001
            log.info("redis unavailable: %s", exc)
            self.backend = "down"

    def get_json(self, key: str):
        if self._client is None:
            return None
        import json

        raw = self._client.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    def set_json(self, key: str, value, ttl: int = 3600) -> None:
        if self._client is None:
            return
        import json

        self._client.setex(key, ttl, json.dumps(value))


class GraphStore:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.backend = "memory"
        self._driver = None
        if not settings.neo4j_uri:
            return
        try:
            from neo4j import GraphDatabase

            driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
                connection_timeout=2,
            )
            driver.verify_connectivity()
            self._driver = driver
            self.backend = "neo4j"
            self.seed()
        except Exception as exc:  # noqa: BLE001
            log.info("neo4j unavailable: %s", exc)
            self.backend = "down"

    def seed(self) -> None:
        if self._driver is None:
            return
        with self._driver.session() as session:
            for drug in DRUGS:
                session.run(
                    """
                    MERGE (d:Drug {id: $id})
                    SET d.name = $name, d.chembl = $chembl, d.drugbank = $drugbank
                    """,
                    id=drug["id"],
                    name=drug["name"],
                    chembl=drug.get("chembl_id"),
                    drugbank=drug.get("drugbank_id"),
                )
                for edge in drug["edges"]:
                    session.run(
                        """
                        MERGE (d:Drug {id: $drug})
                        MERGE (t:Target {symbol: $symbol})
                        MERGE (d)-[rel:MAPS {id: $id}]->(t)
                        SET rel.relation = $relation, rel.claim = $claim, rel.action = $action
                        """,
                        drug=drug["id"],
                        symbol=edge.get("target_symbol") or edge.get("cytokine") or edge["relation"],
                        id=edge["id"],
                        relation=edge["relation"],
                        claim=edge["claim"],
                        action=edge["action"],
                    )
                    if edge.get("cytokine"):
                        session.run(
                            """
                            MERGE (t:Target {symbol: $symbol})
                            MERGE (c:Cytokine {symbol: $cytokine})
                            MERGE (t)-[:MODULATES {id: $id}]->(c)
                            """,
                            symbol=edge.get("target_symbol") or edge["cytokine"],
                            cytokine=edge["cytokine"],
                            id=edge["id"],
                        )

    def neighborhood(self, drug_id: str) -> dict:
        drug = next((item for item in DRUGS if item["id"] == drug_id), None)
        if drug is None:
            raise KeyError(drug_id)
        if self._driver is None:
            return {
                "backend": self.backend,
                "drug": drug_id,
                "edges": drug["edges"],
                "cypher": cypher_for(drug_id),
            }
        with self._driver.session() as session:
            records = session.run(
                """
                MATCH (d:Drug {id: $id})-[rel:MAPS]->(t:Target)
                OPTIONAL MATCH (t)-[:MODULATES]->(c:Cytokine)
                RETURN t.symbol AS target, rel.relation AS relation, rel.claim AS claim, c.symbol AS cytokine
                """,
                id=drug_id,
            )
            rows = [dict(record) for record in records]
        return {"backend": self.backend, "drug": drug_id, "rows": rows, "cypher": cypher_for(drug_id)}


def cypher_for(drug_id: str) -> str:
    return (
        "MATCH (d:Drug {id: '"
        + drug_id
        + "'})-[rel:MAPS]->(t:Target) "
        "OPTIONAL MATCH (t)-[:MODULATES]->(c:Cytokine) "
        "RETURN d, rel, t, c"
    )


def paraphrase(settings: Settings, text: str) -> tuple[str, str]:
    if not settings.llm_api_key or not settings.llm_base_url:
        return text, "template"
    try:
        response = httpx.post(
            settings.llm_base_url.rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            json={
                "model": settings.llm_model,
                "temperature": 0,
                "messages": [
                    {"role": "system", "content": "Paraphrase the laboratory note. Do not add numbers, drugs, or advice."},
                    {"role": "user", "content": text},
                ],
            },
            timeout=8,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return str(content).strip(), "llm"
    except Exception as exc:  # noqa: BLE001
        log.info("llm unavailable: %s", exc)
        return text, "template"
