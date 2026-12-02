"use client";

import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import { useI18n } from "../../lib/i18n";

type Edge = { cytokine?: string | null; relation: string; claim: string; action: string; target_symbol?: string | null };
type Drug = {
  id: string;
  name: string;
  chembl_id: string;
  drugbank_id?: string | null;
  kegg_drug?: string | null;
  stitch_cid?: string | null;
  indications: Record<string, number>;
  edges: Edge[];
  safety_flags: string[];
  kegg_pathways: string[];
  sources: string[];
};

export default function CatalogPage() {
  const { t } = useI18n();
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [query, setQuery] = useState("");

  useEffect(() => {
    api<{ drugs: Drug[] }>("/drugs").then((data) => setDrugs(data.drugs)).catch(() => setDrugs([]));
  }, []);

  const shown = drugs.filter((drug) => {
    const blob = `${drug.name} ${drug.chembl_id} ${drug.drugbank_id || ""} ${drug.edges.map((edge) => edge.action).join(" ")}`.toLowerCase();
    return blob.includes(query.toLowerCase());
  });

  return (
    <div className="stack">
      <header>
        <p className="kicker">{t("داده جاگذاری‌شده", "Placed data")}</p>
        <h1>{t("نقشه دارو به سیتوکین", "Drug to cytokine map")}</h1>
        <p className="lede">
          {t(
            "هر ردیف از سازوکار ChEMBL در ۲ دسامبر ۲۰۲۶ گرفته شده و فقط وقتی شناسه DrugBank یا KEGG با همان صفحه همخوان بوده نگه داشته شده است.",
            "Each row comes from a ChEMBL mechanism retrieved on 2 December 2026. DrugBank and KEGG accessions are kept when they match that molecule."
          )}
        </p>
      </header>
      <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={t("جستجو", "Search")} />
      <div className="cards">
        {shown.map((drug) => (
          <article className="card" key={drug.id}>
            <h2>{drug.name}</h2>
            <p className="mono">
              {drug.chembl_id}
              {drug.drugbank_id ? ` · ${drug.drugbank_id}` : ""}
              {drug.kegg_drug ? ` · ${drug.kegg_drug}` : ""}
              {drug.stitch_cid ? ` · CID ${drug.stitch_cid}` : ""}
            </p>
            <p>{drug.edges.map((edge) => edge.action).join(" · ")}</p>
            <p className="note">
              {t("زمینه‌های فاز ۴", "Phase-4 contexts")}: {Object.entries(drug.indications).filter(([, phase]) => phase >= 4).map(([id]) => id).join(", ") || "—"}
            </p>
            <p className="note">{t("پرچم", "Flags")}: {drug.safety_flags.join(", ") || "—"}</p>
            <p className="mono">{drug.kegg_pathways.join(" ")}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
