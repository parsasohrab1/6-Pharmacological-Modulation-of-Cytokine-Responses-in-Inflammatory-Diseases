"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "../lib/api";
import { useI18n } from "../lib/i18n";

type Health = { services: Record<string, string>; model: string; prior_snapshot: string };
type Bench = { accuracy: number; passes_acceptance: boolean };

export default function HomePage() {
  const { t } = useI18n();
  const [health, setHealth] = useState<Health | null>(null);
  const [healthState, setHealthState] = useState<"loading" | "ok" | "down">("loading");
  const [count, setCount] = useState<number | null>(null);
  const [accuracy, setAccuracy] = useState<number | null>(null);

  useEffect(() => {
    api<Health>("/health")
      .then((data) => {
        setHealth(data);
        setHealthState("ok");
      })
      .catch(() => setHealthState("down"));
    api<{ protocols: unknown[] }>("/protocols").then((data) => setCount(data.protocols.length)).catch(() => setCount(null));
    api<Bench>("/benchmark").then((data) => setAccuracy(data.accuracy)).catch(() => setAccuracy(null));
  }, []);

  return (
    <div className="stack">
      <section className="hero">
        <div>
          <p className="kicker">SI-6 · DrugBank · ChEMBL · KEGG · ODE</p>
          <h1>{t("طرح را پیش از دیدن نمره قفل کنید.", "Lock the protocol before the score.")}</h1>
          <p className="lede">
            {t(
              "PharmaCytoSim یک طرح تعدیل دارویی را ثبت می‌کند و همان متن قفل‌شده را روی شبکه سیتوکینی نسخه‌دار شبیه‌سازی می‌کند. هش ثبت، نمره را در خود ندارد.",
              "PharmaCytoSim registers a drug modulation protocol and simulates that locked text on a versioned cytokine network. The registration hash does not contain the score."
            )}
          </p>
          <div className="actions">
            <Link className="button" href="/register">{t("ثبت طرح", "Register a protocol")}</Link>
            <Link className="button secondary" href="/simulate">{t("شبیه‌سازی آزمایشی", "Sandbox simulation")}</Link>
          </div>
        </div>
        <aside className="panel">
          <p className="kicker">{t("وضعیت سرویس", "Service status")}</p>
          {healthState === "ok" && health ? (
            <ul>
              <li>Neo4j: {health.services.neo4j}</li>
              <li>Cache: {health.services.redis}</li>
              <li>Queue: {health.services.queue}</li>
              <li>LLM: {health.services.llm}</li>
              <li className="mono">{health.model}</li>
              <li className="mono">{health.prior_snapshot.slice(0, 12)}</li>
            </ul>
          ) : healthState === "loading" ? (
            <p>{t("در حال اتصال به API…", "Connecting to the API…")}</p>
          ) : (
            <p>{t("API در دسترس نیست. uvicorn را روی درگاه ۸۰۹۶ روشن کنید.", "The API is not reachable. Start uvicorn on port 8096.")}</p>
          )}
        </aside>
      </section>
      <section className="grid-3">
        <article className="panel stat">
          <b>{accuracy === null ? "—" : `${Math.round(accuracy * 100)}%`}</b>
          <span>{t("بازیابی نوارهای ازپیش‌مشخص", "Pre-specified bands recovered")}</span>
        </article>
        <article className="panel stat">
          <b>{count === null ? "—" : count}</b>
          <span>{t("طرح قابل مشاهده در دفتر", "Protocols visible in the registry")}</span>
        </article>
        <article className="panel stat">
          <b>65%</b>
          <span>{t("کف دقت در اعتبارسنجی بلوغ ۵", "Accuracy floor on the TRL-5 validation")}</span>
        </article>
      </section>
      <section className="modules">
        <h2>{t("پنج ماژول", "Five modules")}</h2>
        {[
          ["01", t("نگاشت دارو–هدف–سیتوکین", "Drug–target–cytokine map"), t("لبه از سازوکار ChEMBL، شناسه DrugBank و KEGG، و CID پاب‌کم برای STITCH.", "Edges from ChEMBL mechanisms, DrugBank and KEGG accessions, and the PubChem CID used by STITCH.")],
          ["02", t("شبیه‌ساز اشغال", "Occupancy simulator"), t("نان خطی اثر دارو بر گره سیتوکینی. نه مدل کامل کمی فارماکولوژی.", "A linear breadboard of drug effect on a cytokine node. Not a full quantitative systems pharmacology model.")],
          ["03", t("ثبت پیش‌نگر", "Pre-registration"), t("شناسه PCS، نسخه، و هش پیش از آنکه نمره بخشی از شیء قابل استناد شود.", "A PCS id, a version, and a hash before the score is part of the citable object.")],
          ["04", t("امتیاز SI-6", "SI-6 fit"), t("دارو، گره، جهت، و طرح سه‌بخشی نگاشت، معادله و ایمنی.", "A drug, a node, a direction, and a mapper–ODE–safety plan.")],
          ["05", t("پرچم خارج از هدف", "Off-target flag"), t("اگر کلاس ادعا با سازوکار نقشه‌شده یکی نباشد، و خطرهای کلاسی برچسب‌دار.", "When the claimed class is not the mapped mechanism, plus labeled class risks.")],
        ].map(([num, title, body]) => (
          <article className="module" key={num}>
            <span className="num">{num}</span>
            <div>
              <h3>{title}</h3>
              <p>{body}</p>
            </div>
          </article>
        ))}
      </section>
      <p className="note">
        {t(
          "بدون Docker، پایگاه SQLite و گراف داخل حافظه کار می‌کند. این سامانه دستگاه پزشکی نیست و دوز پیشنهاد نمی‌کند.",
          "Without Docker the app uses SQLite and an in-memory graph. This is not a medical device and it does not recommend a dose."
        )}
      </p>
    </div>
  );
}
