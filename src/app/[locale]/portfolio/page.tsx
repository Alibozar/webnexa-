import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { locales, type Locale } from "@/lib/content";

const copy = {
  uz: { title: "Portfolio", intro: "Quyidagi materiallar namuna konseptlaridir. Ular real mijozlar uchun bajarilgan ishlar sifatida taqdim etilmaydi.", tag: "DEMO KONSEPT", items: [["Korporativ sayt konsepti", "Kompaniya xizmatlarini taqdim etish uchun namuna."], ["Internet-do‘kon konsepti", "Mahsulot katalogi va buyurtma jarayoni namunasi."], ["CRM dashboard konsepti", "Biznes jarayonlarini boshqarish interfeysi namunasi."]] },
  ru: { title: "Портфолио", intro: "Материалы ниже — демонстрационные концепции, а не проекты, выполненные для реальных клиентов.", tag: "ДЕМО-КОНЦЕПТ", items: [["Концепция корпоративного сайта", "Пример представления услуг компании."], ["Концепция интернет-магазина", "Пример каталога товаров и оформления заказа."], ["Концепция CRM-панели", "Пример интерфейса управления бизнес-процессами."]] },
  en: { title: "Portfolio", intro: "The items below are demo concepts, not projects delivered for real clients.", tag: "DEMO CONCEPT", items: [["Corporate website concept", "A sample presentation of company services."], ["Online store concept", "A sample product catalogue and order flow."], ["CRM dashboard concept", "A sample business process management interface."]] }
} satisfies Record<Locale, { title: string; intro: string; tag: string; items: [string, string][] }>;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!locales.includes(locale as Locale)) return {};
  const titles = { uz: "WEBNEXA portfolio konseptlari", ru: "Демонстрационные проекты WEBNEXA", en: "WEBNEXA portfolio concepts" };
  const descriptions = { uz: "WEBNEXA veb-sayt, internet-do‘kon va CRM demo konseptlari.", ru: "Демонстрационные концепции сайтов, интернет-магазина и CRM от WEBNEXA.", en: "WEBNEXA demo concepts for websites, e-commerce and CRM." };
  return { title: titles[locale as Locale], description: descriptions[locale as Locale] };
}

export default async function PortfolioPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) notFound();
  const locale = raw as Locale;
  const t = copy[locale];
  return <><SiteHeader locale={locale}/><main className="container"><section className="page-hero"><div className="eyebrow">SELECTED CONCEPTS</div><h1>{t.title}</h1><p className="lead">{t.intro}</p></section><div className="grid-4">{t.items.map(([name, description])=><article className="card" key={name}><span className="demo-tag">{t.tag}</span><h2>{name}</h2><p>{description}</p></article>)}</div></main><SiteFooter locale={locale}/></>;
}
