import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { ContactForm } from "@/components/contact-form";
import { locales, type Locale } from "@/lib/content";

export default async function ContactPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) notFound();
  const locale = raw as Locale;
  return <><SiteHeader locale={locale}/><main className="container"><ContactForm locale={locale}/></main><SiteFooter locale={locale}/></>;
}
