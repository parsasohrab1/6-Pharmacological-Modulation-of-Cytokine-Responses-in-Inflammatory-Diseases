"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useI18n } from "../lib/i18n";

const LINKS = [
  { href: "/", fa: "خانه", en: "Home" },
  { href: "/catalog", fa: "داروها", en: "Drugs" },
  { href: "/simulate", fa: "شبیه‌سازی", en: "Simulate" },
  { href: "/register", fa: "ثبت", en: "Register" },
  { href: "/registry", fa: "دفتر", en: "Registry" },
  { href: "/validation", fa: "بلوغ ۵", en: "TRL 5" },
  { href: "/developers", fa: "API", en: "API" },
];

function current(pathname: string, href: string) {
  if (href === "/") return pathname === "/";
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function Frame({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { lang, setLang, t } = useI18n();
  return (
    <>
      <a className="skip" href="#content">{t("پرش به محتوا", "Skip to content")}</a>
      <header className="wrap topbar">
        <Link href="/" className="brand">
          <strong>PharmaCytoSim</strong>
          <span>{t("ثبت پیش‌نگر طرح تعدیل دارویی", "Drug modulation protocol pre-registration")}</span>
        </Link>
        <nav className="nav" aria-label={t("اصلی", "Primary")}>
          {LINKS.map((link) => (
            <Link key={link.href} href={link.href} aria-current={current(pathname, link.href) ? "page" : undefined}>
              {t(link.fa, link.en)}
            </Link>
          ))}
          <button type="button" className="lang" aria-pressed={lang === "en"} onClick={() => setLang(lang === "fa" ? "en" : "fa")}>
            {lang === "fa" ? "English" : "فارسی"}
          </button>
        </nav>
      </header>
      <main id="content" className="wrap">{children}</main>
    </>
  );
}
