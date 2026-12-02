"use client";

import { FormEvent, useEffect, useState } from "react";
import { api } from "../lib/api";
import { useI18n } from "../lib/i18n";

export type ProtocolFields = {
  title: string;
  drug_id: string;
  disease: string;
  mechanism_claim: string;
  primary_node: string;
  primary_readout: string;
  claimed_direction: string;
  hypothesis: string;
  analysis_plan: string;
  primary_endpoint: string;
  population: string;
  comparator: string;
  dose_occupancy: string;
};

type Drug = { id: string; name: string };
type Context = { id: string; fa: string; en: string };
type Catalog = { drugs: Drug[]; contexts: Context[]; nodes: string[] };

const CLAIMS = ["neutralize_ligand", "block_receptor", "jak_inhibit", "glucocorticoid", "cox_inhibit", "trafficking", "costimulation", "bcell", "other"];

export const EMPTY: ProtocolFields = {
  title: "",
  drug_id: "tocilizumab",
  disease: "ra",
  mechanism_claim: "block_receptor",
  primary_node: "IL6",
  primary_readout: "signaling",
  claimed_direction: "down",
  hypothesis: "",
  analysis_plan: "mapper, ode, safety",
  primary_endpoint: "",
  population: "",
  comparator: "baseline context",
  dose_occupancy: "",
};

export function ProtocolForm({
  initial,
  onSubmit,
  submitLabel,
  busy,
}: {
  initial?: Partial<ProtocolFields>;
  onSubmit: (fields: ProtocolFields) => void;
  submitLabel: string;
  busy?: boolean;
}) {
  const { lang, t } = useI18n();
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [fields, setFields] = useState<ProtocolFields>({ ...EMPTY, ...initial });

  useEffect(() => {
    api<Catalog>("/catalog").then(setCatalog).catch(() => setCatalog(null));
  }, []);

  function set<K extends keyof ProtocolFields>(key: K, value: ProtocolFields[K]) {
    setFields((current) => ({ ...current, [key]: value }));
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    onSubmit(fields);
  }

  return (
    <form className="grid" onSubmit={submit}>
      <label>
        {t("عنوان", "Title")}
        <input value={fields.title} onChange={(event) => set("title", event.target.value)} required />
      </label>
      <div className="row">
        <label>
          {t("دارو", "Drug")}
          <select value={fields.drug_id} onChange={(event) => set("drug_id", event.target.value)}>
            {(catalog?.drugs || [{ id: fields.drug_id, name: fields.drug_id }]).map((drug) => (
              <option key={drug.id} value={drug.id}>{drug.name}</option>
            ))}
          </select>
        </label>
        <label>
          {t("زمینه بیماری", "Disease context")}
          <select value={fields.disease} onChange={(event) => set("disease", event.target.value)}>
            {(catalog?.contexts || [{ id: fields.disease, fa: fields.disease, en: fields.disease }]).map((item) => (
              <option key={item.id} value={item.id}>{lang === "fa" ? item.fa : item.en}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="row">
        <label>
          {t("کلاس ادعا", "Claimed class")}
          <select value={fields.mechanism_claim} onChange={(event) => set("mechanism_claim", event.target.value)}>
            {CLAIMS.map((claim) => (
              <option key={claim} value={claim}>{claim}</option>
            ))}
          </select>
        </label>
        <label>
          {t("گره اصلی", "Primary node")}
          <select value={fields.primary_node} onChange={(event) => set("primary_node", event.target.value)}>
            {(catalog?.nodes || ["IL6"]).map((node) => (
              <option key={node} value={node}>{node}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="row">
        <label>
          {t("خوانش", "Readout")}
          <select value={fields.primary_readout} onChange={(event) => set("primary_readout", event.target.value)}>
            <option value="signaling">signaling</option>
            <option value="ligand_level">ligand_level</option>
          </select>
        </label>
        <label>
          {t("جهت ادعا", "Claimed direction")}
          <select value={fields.claimed_direction} onChange={(event) => set("claimed_direction", event.target.value)}>
            <option value="down">down</option>
            <option value="up">up</option>
            <option value="unchanged">unchanged</option>
          </select>
        </label>
      </div>
      <label>
        {t("فرضیه", "Hypothesis")}
        <textarea rows={3} value={fields.hypothesis} onChange={(event) => set("hypothesis", event.target.value)} />
      </label>
      <label>
        {t("طرح تحلیل (mapper, ode, safety)", "Analysis plan (mapper, ode, safety)")}
        <textarea rows={2} value={fields.analysis_plan} onChange={(event) => set("analysis_plan", event.target.value)} />
      </label>
      <div className="row">
        <label>
          {t("پیامد اصلی", "Primary endpoint")}
          <input value={fields.primary_endpoint} onChange={(event) => set("primary_endpoint", event.target.value)} />
        </label>
        <label>
          {t("جمعیت", "Population")}
          <input value={fields.population} onChange={(event) => set("population", event.target.value)} />
        </label>
      </div>
      <div className="row">
        <label>
          {t("مقایسه", "Comparator")}
          <input value={fields.comparator} onChange={(event) => set("comparator", event.target.value)} />
        </label>
        <label>
          {t("اشغال دوز (خالی = پیش‌فرض کلاس)", "Dose occupancy (blank = class default)")}
          <input value={fields.dose_occupancy} onChange={(event) => set("dose_occupancy", event.target.value)} inputMode="decimal" />
        </label>
      </div>
      <button className="primary" type="submit" disabled={busy}>{submitLabel}</button>
    </form>
  );
}

export function payloadOf(fields: ProtocolFields) {
  return {
    title: fields.title,
    drug_id: fields.drug_id,
    disease: fields.disease,
    species: "human",
    mechanism_claim: fields.mechanism_claim,
    primary_node: fields.primary_node,
    primary_readout: fields.primary_readout,
    claimed_direction: fields.claimed_direction,
    hypothesis: fields.hypothesis,
    analysis_plan: fields.analysis_plan,
    primary_endpoint: fields.primary_endpoint,
    population: fields.population,
    comparator: fields.comparator,
    dose_occupancy: fields.dose_occupancy === "" ? null : Number(fields.dose_occupancy),
  };
}
