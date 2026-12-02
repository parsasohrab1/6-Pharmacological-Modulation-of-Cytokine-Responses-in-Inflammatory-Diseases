"use client";

import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import { useI18n } from "../../lib/i18n";

type Case = { id: string; split: string; expected_band: string; band: string; pass: boolean; rationale: string; delta: number };
type Report = {
  accuracy: number;
  passes_acceptance: boolean;
  splits: Record<string, { n: number; accuracy: number; misses: string[] }>;
  leave_one_out: { id: string; full_band: string; loo_band: string; dropped: boolean }[];
  cases: Case[];
  what_this_measures_fa: string;
  what_this_measures_en: string;
};

export default function ValidationPage() {
  const { lang, t } = useI18n();
  const [report, setReport] = useState<Report | null>(null);

  useEffect(() => {
    api<Report>("/benchmark").then(setReport).catch(() => setReport(null));
  }, []);

  if (!report) return <p>{t("گزارش در دسترس نیست.", "The report is not available.")}</p>;

  return (
    <div className="stack">
      <header>
        <p className="kicker">TRL 5</p>
        <h1>{report.passes_acceptance ? t("دروازه قبول شد.", "The gate passed.") : t("دروازه هنوز قبول نشده.", "The gate has not passed.")}</h1>
        <p className="lede">{lang === "fa" ? report.what_this_measures_fa : report.what_this_measures_en}</p>
      </header>
      <section className="grid-3">
        <article className="panel stat"><b>{Math.round(report.accuracy * 100)}%</b><span>{t("کل", "Overall")}</span></article>
        <article className="panel stat"><b>{Math.round((report.splits.landmark?.accuracy || 0) * 100)}%</b><span>landmark · {report.splits.landmark?.n || 0}</span></article>
        <article className="panel stat"><b>{Math.round((report.splits.novel?.accuracy || 0) * 100)}%</b><span>novel · {report.splits.novel?.n || 0}</span></article>
      </section>
      <table>
        <thead>
          <tr>
            <th>{t("مورد", "Case")}</th>
            <th>{t("بخش", "Split")}</th>
            <th>{t("انتظار", "Expected")}</th>
            <th>{t("موتور", "Engine")}</th>
          </tr>
        </thead>
        <tbody>
          {report.cases.map((row) => (
            <tr key={row.id}>
              <td>{row.id}</td>
              <td>{row.split}</td>
              <td>{row.expected_band}</td>
              <td className={row.pass ? "pass" : "miss"}>{row.band}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <ul>
        {report.leave_one_out.map((row) => (
          <li key={row.id}>{row.id}: {row.full_band} → {row.loo_band} {row.dropped ? "drop" : ""}</li>
        ))}
      </ul>
    </div>
  );
}
