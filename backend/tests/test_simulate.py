from pathlib import Path

from app.pharma.benchmark import run_benchmark
from app.pharma.catalog import DRUGS, PARAMETER_HASH, SNAPSHOT_ID
from app.pharma.simulate import content_hash, evaluate


def test_policy_recovers_prespecified_bands():
    report = run_benchmark()
    assert report["passes_acceptance"] is True
    assert report["splits"]["landmark"]["accuracy"] >= 0.65
    assert report["splits"]["novel"]["accuracy"] >= 0.65
    assert all(row["dropped"] for row in report["leave_one_out"])


def test_engine_source_does_not_read_expected_bands():
    source = Path(__file__).resolve().parents[1] / "app" / "pharma" / "simulate.py"
    text = source.read_text(encoding="utf-8")
    assert "expected_band" not in text
    assert "CASES" not in text


def test_registration_hash_excludes_the_score():
    body = {
        "title": "hash",
        "drug_id": "tocilizumab",
        "disease": "ra",
        "species": "human",
        "mechanism_claim": "block_receptor",
        "primary_node": "IL6",
        "primary_readout": "signaling",
        "claimed_direction": "down",
        "hypothesis": "The locked protocol states the drug, the cytokine node, and the direction before the occupancy solver runs.",
        "analysis_plan": "mapper, ode, safety",
        "primary_endpoint": "IL6 signaling down",
        "population": "adults",
        "comparator": "baseline",
    }
    scored = evaluate(body, DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH)
    normalized = {**body, "dose_occupancy": 0.85}
    assert content_hash(normalized) != scored["result_hash"]
    hidden = evaluate(body, DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH, hide_edges=["tocilizumab:IL6:direct_receptor"])
    assert scored["band"] == "high"
    assert hidden["band"] == "low"


def test_ligand_paradox_and_off_target():
    up = evaluate(
        {
            "title": "up",
            "drug_id": "tocilizumab",
            "disease": "ra",
            "mechanism_claim": "block_receptor",
            "primary_node": "IL6",
            "primary_readout": "ligand_level",
            "claimed_direction": "up",
            "hypothesis": "x",
            "analysis_plan": "",
            "primary_endpoint": "",
            "population": "",
            "comparator": "",
        },
        DRUGS,
        snapshot_id=SNAPSHOT_ID,
        parameter_hash=PARAMETER_HASH,
    )
    wrong = evaluate(
        {
            "title": "wrong",
            "drug_id": "vedolizumab",
            "disease": "ibd",
            "mechanism_claim": "neutralize_ligand",
            "primary_node": "TNF",
            "primary_readout": "signaling",
            "claimed_direction": "down",
            "hypothesis": "x",
            "analysis_plan": "",
            "primary_endpoint": "",
            "population": "",
            "comparator": "",
        },
        DRUGS,
        snapshot_id=SNAPSHOT_ID,
        parameter_hash=PARAMETER_HASH,
    )
    assert up["direction"] == "up"
    assert up["band"] == "high"
    assert wrong["off_target"] is True
    assert wrong["band"] == "low"
