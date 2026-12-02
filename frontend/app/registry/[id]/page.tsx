"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api, translateError } from "../../../lib/api";
import { useI18n } from "../../../lib/i18n";

type Version = {
  state: string;
  version: number;
  payload: { title: string; drug_id: string; disease: string; primary_node: string; hypothesis: string };
  validation?: { band: string; score: number; narrative_fa: string; narrative_en: string; delta: number; off_target: boolean; safety_flags: string[] } | null;
  fit?: { total: number; ready: boolean } | null;
  content_hash?: string | null;
  result_hash?: string | null;
  prior_snapshot?: string | null;
};

type Protocol = {
  id: string;
  status: string;
  owned: boolean;
  version: Version;
};

export default function ProtocolPage() {
  const params = useParams<{ id: string }>();
  const { lang, t } = useI18n();
  const [row, setRow] = useState<Protocol | null>(null);
  const [error, setError] = useState("");
  const [reproduce, setReproduce] = useState<string>("");

  function load() {
    api<Protocol>(`/protocols/${params.id}`, {}, true).then(setRow).catch((exc) => setError(translateError(exc instanceof Error ? exc.message : "", lang)));
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params.id]);

  async function lock() {
    setError("");
    try {
      await api(`/protocols/${params.id}/lock`, { method: "POST" }, true);
      load();
    } catch (exc) {
      setError(translateError(exc instanceof Error ? exc.message : "", lang));
    }
  }

  async function runReproduce() {
    const data = await api<{ reproducible: boolean; locked_band: string; fresh_band: string }>(`/protocols/${params.id}/reproduce`, { method: "POST" });
    setReproduce(`${data.reproducible ? "ok" : "drift"} · ${data.locked_band} / ${data.fresh_band}`);
  }

  if (!row) return <p className="error">{error || t("در حال خواندن", "Loading")}</p>;
  const version = row.version;
  const validation = version.validation;

  return (
    <div className="stack">
      <header>
        <p className="kicker">{row.id} · v{version.version} · {version.state}</p>
        <h1>{version.payload.title}</h1>
        <p>
          {version.payload.drug_id} · {version.payload.disease} · {version.payload.primary_node}
        </p>
      </header>
      {validation ? (
        <section className="panel">
          <p><span className={`badge ${validation.band}`}>{validation.band}</span> {validation.score}</p>
          <p>{lang === "fa" ? validation.narrative_fa : validation.narrative_en}</p>
          <p className="mono">{t("هش بدنه", "Body hash")} {version.content_hash}</p>
          <p className="mono">{t("هش نتیجه", "Result hash")} {version.result_hash}</p>
          <p className="note">{t("هش بدنه نمره را در بر ندارد.", "The body hash does not contain the score.")}</p>
        </section>
      ) : (
        <section className="panel">
          <p>{version.payload.hypothesis}</p>
          {row.owned ? <button className="primary" type="button" onClick={lock}>{t("قفل و نمره‌دهی", "Lock and score")}</button> : null}
        </section>
      )}
      {version.state === "locked" ? (
        <button className="secondary" type="button" onClick={runReproduce}>{t("بازتولید", "Reproduce")}</button>
      ) : null}
      {reproduce ? <p className="mono">{reproduce}</p> : null}
      {error ? <p className="error">{error}</p> : null}
    </div>
  );
}
