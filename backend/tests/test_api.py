from fastapi.testclient import TestClient

from app.main import create_app


def test_lock_hides_score_from_the_content_hash():
    app = create_app()
    client = TestClient(app)
    headers = {"X-API-Key": "pcs_demo_dev"}
    created = client.post(
        "/protocols",
        headers=headers,
        json={
            "title": "API lock",
            "drug_id": "anakinra",
            "disease": "ra",
            "mechanism_claim": "block_receptor",
            "primary_node": "IL1B",
            "primary_readout": "signaling",
            "claimed_direction": "down",
            "hypothesis": "The locked protocol states the drug, the cytokine node, and the direction before the occupancy solver runs.",
            "analysis_plan": "mapper, ode, safety",
            "primary_endpoint": "IL1B signaling down",
            "population": "adults",
            "comparator": "baseline",
            "investigator_alias": "tester",
            "consent": True,
        },
    )
    assert created.status_code == 201
    ident = created.json()["id"]
    locked = client.post(f"/protocols/{ident}/lock", headers=headers)
    assert locked.status_code == 200
    version = locked.json()["version"]
    assert version["state"] == "locked"
    assert version["content_hash"] != version["result_hash"]
    assert version["validation"]["band"] == "high"
    reproduced = client.post(f"/protocols/{ident}/reproduce")
    assert reproduced.status_code == 200
    assert reproduced.json()["reproducible"] is True


def test_health_and_catalog_place_real_identifiers():
    client = TestClient(create_app())
    health = client.get("/health")
    assert health.status_code == 200
    catalog = client.get("/catalog").json()
    drugbank = [drug["drugbank_id"] for drug in catalog["drugs"] if drug["drugbank_id"]]
    assert len(drugbank) >= 40
    assert any(drug["chembl_id"] == "CHEMBL1237022" for drug in catalog["drugs"])
