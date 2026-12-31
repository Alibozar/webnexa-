"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import type { Locale } from "@/lib/content";

const copy = {
  uz: { title: "Loyihangizni boshlaymiz", intro: "Vazifangizni yuboring. Mutaxassisimiz siz bilan bog‘lanadi.", name: "Ismingiz", contact: "Telefon yoki Telegram", service: "Xizmat turi", brief: "Loyiha haqida", consent: "Murojaatimga javob berish uchun ma’lumotlarimdan foydalanilishiga roziman.", privacy: "Maxfiylik siyosati loyihasi", send: "Murojaat yuborish", sending: "Yuborilmoqda…", success: "Murojaatingiz qabul qilindi. Tez orada bog‘lanamiz.", error: "Murojaat yuborilmadi. Birozdan so‘ng qayta urinib ko‘ring.", placeholderName: "Ism familiya", placeholderContact: "+998 … yoki Telegram username", placeholderService: "Masalan, korporativ sayt" },
  ru: { title: "Давайте начнём ваш проект", intro: "Опишите задачу. Наш специалист свяжется с вами.", name: "Ваше имя", contact: "Телефон или Telegram", service: "Тип услуги", brief: "О проекте", consent: "Я согласен(на) на использование моих данных для ответа на обращение.", privacy: "Проект политики конфиденциальности", send: "Отправить заявку", sending: "Отправка…", success: "Заявка принята. Мы скоро свяжемся с вами.", error: "Не удалось отправить заявку. Попробуйте позже.", placeholderName: "Имя и фамилия", placeholderContact: "+998 … или имя пользователя Telegram", placeholderService: "Например, корпоративный сайт" },
  en: { title: "Let’s start your project", intro: "Tell us what you need. A specialist will get in touch.", name: "Your name", contact: "Phone or Telegram", service: "Service type", brief: "Project details", consent: "I agree to the use of my details to respond to this enquiry.", privacy: "Privacy notice draft", send: "Send enquiry", sending: "Sending…", success: "Your enquiry has been received. We’ll be in touch soon.", error: "Could not send your enquiry. Please try again later.", placeholderName: "Full name", placeholderContact: "+998 … or Telegram username", placeholderService: "For example, corporate website" },
} satisfies Record<Locale, Record<string, string>>;

export function ContactForm({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setMessage("");
    const form = new FormData(event.currentTarget);
    try {
      const response = await fetch("/api/leads", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: form.get("name"),
          contact: form.get("contact"),
          service: form.get("service") || null,
          brief: form.get("brief") || null,
          preferred_locale: locale,
          consent: form.get("consent") === "on",
          company_website: form.get("company_website"),
        }),
      });
      if (!response.ok) throw new Error("Request failed");
      event.currentTarget.reset();
      setMessage(t.success);
    } catch {
      setMessage(t.error);
    } finally {
      setBusy(false);
    }
  }
  return <section className="page-hero">
    <div className="eyebrow">WEBNEXA · CONTACT</div>
    <h1>{t.title}</h1>
    <p className="lead">{t.intro}</p>
    <form className="form" onSubmit={submit}>
      <label aria-hidden="true" className="sr-only">Website<input name="company_website" tabIndex={-1} autoComplete="off" /></label>
      <label>{t.name}<input name="name" autoComplete="name" placeholder={t.placeholderName} minLength={2} maxLength={120} required /></label>
      <label>{t.contact}<input name="contact" autoComplete="tel" placeholder={t.placeholderContact} minLength={5} maxLength={180} required /></label>
      <label>{t.service}<input name="service" placeholder={t.placeholderService} maxLength={100} /></label>
      <label>{t.brief}<textarea name="brief" maxLength={5000} /></label>
      <label className="consent"><input name="consent" type="checkbox" required /> <span>{t.consent} <Link href={`/${locale}/privacy`}>{t.privacy}</Link>.</span></label>
      <button className="button" type="submit" disabled={busy}>{busy ? t.sending : t.send}</button>
      <p role="status" aria-live="polite" className="form-status">{message}</p>
    </form>
  </section>;
}
