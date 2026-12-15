"""Export maturity-level-5 results.json and figures for the ECN article pack."""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.pharma.benchmark import run_benchmark  # noqa: E402
from app.pharma.catalog import DRUGS, PARAMETER_HASH, SNAPSHOT_ID  # noqa: E402
from app.pharma.network import NODES, PATHWAYS  # noqa: E402

ARTICLE = ROOT / "article"
FIGURES = ARTICLE / "figures"
VALIDATION = ROOT / "data" / "validation" / "trl5_report.json"
MANIFEST = ROOT / "data" / "snapshot" / "manifest.json"


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def fig1_band_recovery(report: dict, out: Path) -> None:
    splits = report["splits"]
    labels = ["Landmark", "Novel"]
    acc = [splits["landmark"]["accuracy"], splits["novel"]["accuracy"]]
    n = [splits["landmark"]["n"], splits["novel"]["n"]]
    fig, ax = plt.subplots(figsize=(5.2, 3.4))
    bars = ax.bar(labels, acc, color=["#1f4e79", "#5b8c5a"], width=0.55)
    ax.axhline(0.65, color="#b85c38", linestyle="--", linewidth=1.2, label="Acceptance floor 0.65")
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Band recovery accuracy")
    ax.set_title("Recovery of pre-specified directional bands")
    for bar, a, count in zip(bars, acc, n):
        ax.text(bar.get_x() + bar.get_width() / 2, a + 0.03, f"{a:.2f}\n(n={count})", ha="center", va="bottom")
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(out.with_suffix(".tif"), bbox_inches="tight", dpi=600)
    plt.close(fig)


def fig2_case_scores(report: dict, out: Path) -> None:
    cases = report["cases"]
    order = sorted(cases, key=lambda c: (0 if c["split"] == "landmark" else 1, -c["score"], c["id"]))
    y = np.arange(len(order))
    colors = {"high": "#1f4e79", "moderate": "#c4a35a", "low": "#8b3a3a"}
    fig, ax = plt.subplots(figsize=(6.4, 7.2))
    ax.barh(y, [c["score"] for c in order], color=[colors[c["band"]] for c in order], height=0.72)
    ax.set_yticks(y)
    ax.set_yticklabels([c["id"] for c in order], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("Policy score (0–100)")
    ax.set_xlim(0, 105)
    ax.set_title("Per-protocol policy scores by recovered band")
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=colors[k]) for k in ("high", "moderate", "low")
    ]
    ax.legend(handles, ["high", "moderate", "low"], frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(out.with_suffix(".tif"), bbox_inches="tight", dpi=600)
    plt.close(fig)


def fig3_leave_one_out(report: dict, out: Path) -> None:
    rows = report["leave_one_out"]
    labels = [r["id"] for r in rows]
    full = [{"high": 3, "moderate": 2, "low": 1}[r["full_band"]] for r in rows]
    loo = [{"high": 3, "moderate": 2, "low": 1}[r["loo_band"]] for r in rows]
    x = np.arange(len(rows))
    width = 0.35
    fig, ax = plt.subplots(figsize=(5.8, 3.6))
    ax.bar(x - width / 2, full, width, label="Full map", color="#1f4e79")
    ax.bar(x + width / 2, loo, width, label="Hidden edge", color="#8b3a3a")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=15, ha="right", fontsize=8)
    ax.set_yticks([1, 2, 3])
    ax.set_yticklabels(["low", "moderate", "high"])
    ax.set_ylim(0.5, 3.6)
    ax.set_ylabel("Band")
    ax.set_title("Leave-one-out edge hiding drops the band")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(out.with_suffix(".tif"), bbox_inches="tight", dpi=600)
    plt.close(fig)


def fig_graphical_abstract(report: dict, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    boxes = [
        (0.3, 3.2, 2.4, 1.4, "ChEMBL / DrugBank\nplaced drug map"),
        (3.5, 3.2, 2.8, 1.4, "Lock protocol\n(hash excludes band)"),
        (7.0, 3.2, 2.6, 1.4, "Occupancy\nbreadboard"),
        (2.0, 0.6, 2.8, 1.4, f"Landmark {report['splits']['landmark']['accuracy']:.0%}"),
        (5.4, 0.6, 2.8, 1.4, f"Novel {report['splits']['novel']['accuracy']:.0%}"),
    ]
    for x, y, w, h, text in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, fill=True, facecolor="#eef3f8", edgecolor="#1f4e79", linewidth=1.4))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9, color="#1f2a37")
    ax.annotate("", xy=(3.4, 3.9), xytext=(2.8, 3.9), arrowprops=dict(arrowstyle="->", color="#1f4e79", lw=1.6))
    ax.annotate("", xy=(6.9, 3.9), xytext=(6.4, 3.9), arrowprops=dict(arrowstyle="->", color="#1f4e79", lw=1.6))
    ax.annotate("", xy=(3.4, 2.0), xytext=(4.9, 3.1), arrowprops=dict(arrowstyle="->", color="#5b8c5a", lw=1.4))
    ax.annotate("", xy=(6.8, 2.0), xytext=(8.3, 3.1), arrowprops=dict(arrowstyle="->", color="#5b8c5a", lw=1.4))
    ax.set_title("PharmaCytoSim — prospective pharmacological modulation protocols", fontsize=11, pad=8)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def build_results(report: dict, gates: dict) -> dict:
    drugbank = [d["drugbank_id"] for d in DRUGS if d.get("drugbank_id")]
    pmids = sorted({item["pmid"] for drug in DRUGS for item in drug.get("literature") or []})
    band_counts = Counter(c["band"] for c in report["cases"])
    return {
        "product": "PharmaCytoSim",
        "study": "Prospective pharmacological modulation protocol pre-registration with occupancy breadboard scoring on a ChEMBL-placed cytokine network",
        "maturity_level": 5,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "snapshot_id": SNAPSHOT_ID,
        "parameter_hash": PARAMETER_HASH,
        "dataset_provenance": {
            "primary": "ChEMBL mechanisms and indication phases (EMBL-EBI, CC BY-SA 3.0)",
            "crossrefs": "DrugBank / KEGG Drug identifiers from Wikipedia infoboxes when ChEMBL page matches placed molecule; PubChem CID as STITCH chemical key; Europe PMC title-token literature anchors",
            "snapshot_retrieved": json.loads(MANIFEST.read_text(encoding="utf-8")).get("retrieved"),
            "snapshot_hash": json.loads(MANIFEST.read_text(encoding="utf-8")).get("snapshot"),
            "n_drugs": len(DRUGS),
            "n_drugbank": len(drugbank),
            "n_nodes": len(NODES),
            "n_pathways": len(PATHWAYS),
            "n_pmids": len(pmids),
            "pmids": pmids,
            "notes": "Not patient-level trial reanalysis; not a medical device; not a dose recommendation.",
        },
        "gates": gates,
        "metrics": {
            "acceptance_threshold": report["acceptance_threshold"],
            "overall_accuracy": report["accuracy"],
            "passes_acceptance": report["passes_acceptance"],
            "splits": report["splits"],
            "leave_one_out": report["leave_one_out"],
            "band_counts": dict(band_counts),
            "cases": report["cases"],
            "what_this_measures": report["what_this_measures_en"],
        },
        "headline": {
            "landmark_n": report["splits"]["landmark"]["n"],
            "landmark_accuracy": report["splits"]["landmark"]["accuracy"],
            "novel_n": report["splits"]["novel"]["n"],
            "novel_accuracy": report["splits"]["novel"]["accuracy"],
            "loo_all_dropped": all(r["dropped"] for r in report["leave_one_out"]),
            "n_drugs": len(DRUGS),
            "n_drugbank": len(drugbank),
            "n_nodes": len(NODES),
            "n_pmids": len(pmids),
        },
        "figures": {
            "fig1": "fig1_band_recovery.png",
            "fig2": "fig2_case_scores.png",
            "fig3": "fig3_leave_one_out.png",
            "graphical_abstract": "graphical-abstract.png",
        },
        "limits": [
            "Linear occupancy breadboard — not PBPK and not patient-level matrix reanalysis.",
            "Band recovery measures fidelity to a pre-specified policy on a placed map, not prospective clinical accuracy.",
            "ChEMBL indication phase is used as placed; marketed drugs can still sit below phase 4 in that table.",
            "Not a medical device and does not recommend doses.",
        ],
        "mutex_note": "Distinct from CardioCytokineTx (CV trial evidence chains), FateMap (stem-cell fate priors), and other cytokine-family siblings (immunometabolism, nutrition, dialogue).",
    }


def main() -> None:
    _style()
    ARTICLE.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    report = run_benchmark()
    gates = json.loads(VALIDATION.read_text(encoding="utf-8"))["gates"]
    results = build_results(report, gates)
    (ARTICLE / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fig1_band_recovery(report, FIGURES / "fig1_band_recovery.png")
    fig2_case_scores(report, FIGURES / "fig2_case_scores.png")
    fig3_leave_one_out(report, FIGURES / "fig3_leave_one_out.png")
    fig_graphical_abstract(report, FIGURES / "graphical-abstract.png")
    # also copy GA to article root for EM upload convenience
    ga = (FIGURES / "graphical-abstract.png").read_bytes()
    (ARTICLE / "graphical-abstract.png").write_bytes(ga)
    print(json.dumps({"ok": True, "accuracy": report["accuracy"], "figures": list(FIGURES.glob("*"))}, default=str))


if __name__ == "__main__":
    main()
