import Link from "next/link";
import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { locales, messages, localizedPackages, localizedServices, type Locale } from "@/lib/content";

export default async function HomePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) notFound();
  const locale = raw as Locale;
  const t = messages[locale];
  const copy = {
    uz: { about: "Narxlar boshlang‘ich taklif. Yakuniy smeta texnik topshiriqdan keyin beriladi.", allPrices: "Barcha tariflar", more: "Batafsil" },
    ru: { about: "Цены являются ориентировочными. Итоговая смета составляется после согласования технического задания.", allPrices: "Все тарифы", more: "Подробнее" },
    en: { about: "Prices are indicative. A final quote is prepared after the project requirements are agreed.", allPrices: "View all packages", more: "Learn more" }
  }[locale];
  return <><SiteHeader locale={locale}/><main>
    <section className="hero"><div className="container hero-grid"><div><div className="eyebrow">{t.eyebrow}</div><h1>{t.heroTitle} <span className="gradient-text">WEBNEXA</span></h1><p className="lead">{t.heroText}</p><div className="hero-actions"><Link className="button" href={`/${locale}/contact`}>{t.cta} →</Link><Link className="button secondary" href={`/${locale}/services`}>{t.nav[0]}</Link></div></div><div className="visual-card" aria-label="WEBNEXA visual identity concept"><div className="visual-symbol" aria-hidden="true">W</div></div></div></section>
    <section className="section"><div className="container"><div className="section-head"><h2>{t.servicesTitle}</h2><p>{t.servicesText}</p></div><div className="grid-4">{localizedServices[locale].map(s=><article className="card" key={s.title}><div className="card-icon" aria-hidden="true">{s.icon}</div><h3>{s.title}</h3><p>{s.description}</p><Link className="text-link" href={`/${locale}/services`}>{copy.more} →</Link></article>)}</div></div></section>
    <section className="section alt"><div className="container"><div className="section-head"><h2>{t.pricingTitle}</h2><p>{t.pricingText}</p></div><div className="grid-4">{localizedPackages[locale].map(p=><article className="card" key={p.name}><h3>{p.name}</h3><div className="price">{p.price}</div><p>{p.detail}</p></article>)}</div><p className="muted">{copy.about}</p><Link className="button secondary" href={`/${locale}/pricing`}>{copy.allPrices} →</Link></div></section>
    <section className="section" id="about"><div className="container cta-panel"><div><h2>{t.contactTitle}</h2><p className="muted">{t.contactText}</p></div><Link className="button" href={`/${locale}/contact`}>{t.cta} →</Link></div></section>
  </main><SiteFooter locale={locale}/></>;
}
