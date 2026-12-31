import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { locales, localizedServices, type Locale } from "@/lib/content";

const seo = {
  uz: { title: "Veb-sayt va CRM ishlab chiqish xizmatlari", description: "WEBNEXA: landing page, korporativ sayt, internet-do‘kon, CRM va maxsus web-ilovalar." },
  ru: { title: "Разработка сайтов, интернет-магазинов и CRM", description: "Услуги WEBNEXA: лендинги, корпоративные сайты, интернет-магазины, CRM и веб-приложения." },
  en: { title: "Website, e-commerce and CRM development", description: "WEBNEXA builds landing pages, corporate websites, online stores, CRM systems and custom web apps." }
} satisfies Record<Locale, { title: string; description: string }>;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) return {};
  const item = seo[raw as Locale];
  return { title: item.title, description: item.description };
}

export default async function ServicesPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) notFound();
  const locale = raw as Locale;
  const copy = {
    uz: { heading: "Xizmatlarimiz", intro: "Biznesingiz uchun saytlar, e-commerce va maxsus raqamli mahsulotlar.", cta: "Loyiha bo‘yicha bog‘lanish" },
    ru: { heading: "Наши услуги", intro: "Сайты, электронная коммерция и индивидуальные цифровые продукты для вашего бизнеса.", cta: "Обсудить проект" },
    en: { heading: "Our services", intro: "Websites, e-commerce and custom digital products for your business.", cta: "Discuss your project" }
  }[locale];
  return <><SiteHeader locale={locale}/><main className="container"><section className="page-hero"><div className="eyebrow">WEBNEXA SERVICES</div><h1>{copy.heading}</h1><p className="lead">{copy.intro}</p></section><div className="grid-4">{localizedServices[locale].map(s=><article className="card" key={s.title}><div className="card-icon" aria-hidden="true">{s.icon}</div><h2>{s.title}</h2><p>{s.description}</p></article>)}</div><p><a className="button" href={`/${locale}/contact`}>{copy.cta}</a></p></main><SiteFooter locale={locale}/></>;
}