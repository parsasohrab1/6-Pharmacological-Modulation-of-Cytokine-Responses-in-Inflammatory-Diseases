"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import { useI18n } from "../../lib/i18n";

type Card = {
  id: string;
  title: string;
  drug_id: string;
  disease: string;
  primary_node: string;
  status: string;
  band?: string | null;
  investigator_alias: string;
};

export default function RegistryPage() {
  const { t } = useI18n();
  const [rows, setRows] = useState<Card[]>([]);

  useEffect(() => {
    api<{ protocols: Card[] }>("/protocols", {}, true).then((data) => setRows(data.protocols)).catch(() => setRows([]));
  }, []);

  return (
    <div className="stack">
      <header>
        <p className="kicker">{t("دفتر", "Registry")}</p>
        <h1>{t("طرح‌های قابل دیدن", "Visible protocols")}</h1>
      </header>
      <table>
        <thead>
          <tr>
            <th>{t("شناسه", "Id")}</th>
            <th>{t("عنوان", "Title")}</th>
            <th>{t("دارو", "Drug")}</th>
            <th>{t("زمینه", "Context")}</th>
            <th>{t("نوار", "Band")}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              <td><Link href={`/registry/${row.id}`}>{row.id}</Link></td>
              <td>{row.title}</td>
              <td>{row.drug_id}</td>
              <td>{row.disease}</td>
              <td>{row.band ? <span className={`badge ${row.band}`}>{row.band}</span> : row.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
