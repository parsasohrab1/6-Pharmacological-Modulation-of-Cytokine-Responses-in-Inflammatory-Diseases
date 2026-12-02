"use client";

import { useState } from "react";
import { api, translateError } from "../../lib/api";
import { useI18n } from "../../lib/i18n";
import { ProtocolForm, payloadOf, type ProtocolFields } from "../../components/ProtocolForm";

type Validation = {
  band: string;
  score: number;
  direction: string;
  delta: number;
  off_target: boolean;
  relation: string;
  safety_flags: string[];
  narrative_fa: string;
  narrative_en: string;
  sources: string[];
  stable: boolean;
};

export default function SimulatePage() {
  const { lang, t } = useI18n();
  const [error, setError] = useState("");
  const [result, setResult] = useState<Validation | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(fields: ProtocolFields) {
    setBusy(true);
    setError("");
    try {
      const data = await api<{ validation: Validation }>("/simulate", { method: "POST", body: JSON.stringify(payloadOf(fields)) }, true);
      setResult(data.validation);
    } catch (exc) {
      setResult(null);
      setError(translateError(exc instanceof Error ? exc.message : "", lang));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <header>
        <p className="kicker">{t("آزمایشگاه", "Sandbox")}</p>
        <h1>{t("شبیه‌سازی بدون قفل", "Simulate without locking")}</h1>
      </header>
      <section className="split">
        <ProtocolForm onSubmit={onSubmit} submitLabel={t("اجرا", "Run")} busy={busy} />
        <aside className="panel">
          {error ? <p className="error">{error}</p> : null}
          {result ? (
            <>
              <p className="kicker">{t("نوار آزمایشی", "Sandbox band")}</p>
              <p><span className={`badge ${result.band}`}>{result.band}</span> {result.score}</p>
              <p>
                {result.direction} ({result.delta > 0 ? "+" : ""}
                {Math.round(result.delta * 100)}%) · {result.relation}
                {result.off_target ? ` · ${t("خارج از هدف", "off-target")}` : ""}
                {result.stable ? "" : ` · ${t("ناپایدار", "unstable")}`}
              </p>
              <p>{lang === "fa" ? result.narrative_fa : result.narrative_en}</p>
              <p className="note">{t("منابع", "Sources")}: {result.sources.join(", ")}</p>
              <p className="note">{t("پرچم", "Flags")}: {result.safety_flags.join(", ") || "—"}</p>
            </>
          ) : (
            <p className="note">{t("نمره این صفحه قابل استناد نیست.", "The score on this page is not citable.")}</p>
          )}
        </aside>
      </section>
    </div>
  );
}
