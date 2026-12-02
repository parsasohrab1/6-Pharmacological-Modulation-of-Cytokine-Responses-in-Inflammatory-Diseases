"use client";

import { useI18n } from "../../lib/i18n";

export default function DevelopersPage() {
  const { t } = useI18n();
  return (
    <div className="stack">
      <header>
        <p className="kicker">API</p>
        <h1>{t("کلید آزمایشگاهی", "Laboratory key")}</h1>
        <p className="lede"><span className="mono">pcs_demo_dev</span></p>
      </header>
      <section className="panel">
        <p className="mono">GET /health</p>
        <p className="mono">GET /catalog</p>
        <p className="mono">GET /drugs/{"{id}"}</p>
        <p className="mono">POST /simulate</p>
        <p className="mono">POST /protocols</p>
        <p className="mono">POST /protocols/{"{id}"}/lock</p>
        <p className="mono">POST /protocols/{"{id}"}/reproduce</p>
        <p className="mono">GET /benchmark</p>
        <p className="mono">DELETE /account</p>
      </section>
      <p className="note">
        {t(
          "حذف حساب با تأیید نام مستعار، خروجی حساب، و رضایت پیش از ذخیره برای GDPR در همین API است.",
          "Account erasure with alias confirmation, account export, and consent before storage are the GDPR surface of this API."
        )}
      </p>
    </div>
  );
}
