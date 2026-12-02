"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api, translateError } from "../../lib/api";
import { useI18n } from "../../lib/i18n";
import { ProtocolForm, payloadOf, type ProtocolFields } from "../../components/ProtocolForm";

export default function RegisterPage() {
  const { lang, t } = useI18n();
  const router = useRouter();
  const [alias, setAlias] = useState("");
  const [institution, setInstitution] = useState("");
  const [consent, setConsent] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(fields: ProtocolFields) {
    setBusy(true);
    setError("");
    try {
      const created = await api<{ id: string }>(
        "/protocols",
        { method: "POST", body: JSON.stringify({ ...payloadOf(fields), investigator_alias: alias, institution, consent }) },
        true
      );
      router.push(`/registry/${created.id}`);
    } catch (exc) {
      setError(translateError(exc instanceof Error ? exc.message : "", lang));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <header>
        <p className="kicker">PCS</p>
        <h1>{t("ثبت پیش‌نگر", "Pre-register")}</h1>
        <p className="lede">{t("قفل بعد از ذخیره، روی صفحه طرح انجام می‌شود. تا پیش از قفل نمره‌ای در شیء ثبت نیست.", "Locking happens on the protocol page after the draft is stored. Until then the record has no score.")}</p>
      </header>
      <section className="split">
        <ProtocolForm onSubmit={onSubmit} submitLabel={t("ذخیره پیش‌نویس", "Save draft")} busy={busy} />
        <aside className="panel">
          <label>
            {t("نام مستعار", "Alias")}
            <input value={alias} onChange={(event) => setAlias(event.target.value)} />
          </label>
          <label>
            {t("نهاد", "Institution")}
            <input value={institution} onChange={(event) => setInstitution(event.target.value)} />
          </label>
          <label className="check">
            <input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} />
            <span>{t("با ذخیره این طرح برای دفتر پژوهشی موافقم. ایمیل خواسته نمی‌شود.", "I agree to store this protocol in the research registry. Email is not required.")}</span>
          </label>
          {error ? <p className="error">{error}</p> : null}
        </aside>
      </section>
    </div>
  );
}
