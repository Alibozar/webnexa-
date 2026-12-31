import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { locales, localizedPackages, type Locale } from "@/lib/content";

const seo = {
  uz: { title: "Website va CRM ishlab chiqish narxlari", description: "WEBNEXA sayt, internet-do‘kon va CRM ishlab chiqish paketlari hamda boshlang‘ich narxlari." },
  ru: { title: "Цены на разработку сайтов и CRM", description: "Пакеты WEBNEXA для сайтов, интернет-магазинов и CRM. Итоговая стоимость зависит от технического задания." },
  en: { title: "Website and CRM development pricing", description: "Explore WEBNEXA starter packages for websites, online stores and CRM projects." }
} satisfies Record<Locale, { title: string; description: string }>;

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) return {};
  const item = seo[raw as Locale];
  return { title: item.title, description: item.description };
}

export default async function PricingPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) notFound();
  const locale = raw as Locale;
  const copy = {
    uz: { heading: "Narxlar va tariflar", intro: "Boshlang‘ich narxlar. Yakuniy taklif loyiha hajmi va integratsiyalarga qarab hisoblanadi.", note: "Domen, hosting, litsenziyalar, to‘lov provayderlari va tashqi servislar haqi alohida kelishiladi.", cta: "Narxni aniqlashtirish" },
    ru: { heading: "Цены и пакеты", intro: "Стартовые цены. Итоговое предложение рассчитывается с учётом объёма проекта и интеграций.", note: "Домен, хостинг, лицензии, платёжные провайдеры и внешние сервисы оплачиваются отдельно по согласованию.", cta: "Уточнить стоимость" },
    en: { heading: "Pricing and packages", intro: "Starting prices. The final proposal depends on project scope and integrations.", note: "Domain, hosting, licences, payment providers and third-party services are agreed and charged separately.", cta: "Request a quote" }
  }[locale];
  return <><SiteHeader locale={locale}/><main className="container"><section className="page-hero"><div className="eyebrow">PRICING</div><h1>{copy.heading}</h1><p className="lead">{copy.intro}</p></section><div className="grid-4">{localizedPackages[locale].map(p=><article className="card" key={p.name}><h2>{p.name}</h2><div className="price">{p.price}</div><p>{p.detail}</p></article>)}</div><p className="muted">{copy.note}</p><p><a className="button" href={`/${locale}/contact`}>{copy.cta}</a></p></main><SiteFooter locale={locale}/></>;
}