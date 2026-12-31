import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { SiteHeader } from "@/components/site-header";
import { SiteFooter } from "@/components/site-footer";
import { locales, type Locale } from "@/lib/content";

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { locale } = await params;
  if (!locales.includes(locale as Locale)) return {};
  const copy = {
    uz: { title: "Maxfiylik siyosati loyihasi", description: "WEBNEXA saytida shaxsiy ma’lumotlarni qayta ishlash haqida dastlabki ma’lumot." },
    ru: { title: "Проект политики конфиденциальности", description: "Предварительная информация об обработке персональных данных на сайте WEBNEXA." },
    en: { title: "Privacy notice draft", description: "Preliminary information about personal data processing on the WEBNEXA website." }
  }[locale as Locale];
  return { title: copy.title, description: copy.description, robots: { index: false, follow: true } };
}

const copy = {
  uz: { title: "Maxfiylik siyosati — loyiha", warning: "MUHIM: bu sahifa huquqiy tekshiruvdan o‘tmagan dastlabki loyiha. Mas’ul tashkilot rekvizitlari, aloqa manzili, ma’lumotlarni saqlash muddati, joylashuv, uzatish asoslari va foydalanuvchi murojaatlari tartibi aniqlanmaguncha production’da yakuniy siyosat sifatida ishlatilmasin.", intro: "Sayt orqali yuborilgan murojaatda ism, aloqa ma’lumoti, tanlangan xizmat va loyiha tavsifi qayta ishlanishi mumkin. Murojaatga javob berish va loyiha bo‘yicha aloqa qilish maqsadida ishlatiladi.", consent: "Murojaat yuborishdan oldin foydalanuvchi ma’lumotlardan shu maqsadda foydalanishga rozilik bildiradi. Rozilik vaqti backendda qayd etiladi.", rights: "Ma’lumotlarga kirish, ularni tuzatish yoki o‘chirish bo‘yicha so‘rov yuborish kanali va so‘rovni bajarish tartibi tashkilot tomonidan to‘ldirilishi shart.", retention: "Saqlash muddati va o‘chirish mezonlari mas’ul tashkilot tomonidan tasdiqlanishi kerak; ushbu loyihada muddat hali belgilanmagan.", contact: "Mas’ul tashkilot nomi, manzili va maxfiylik bo‘yicha aloqa: [tasdiqlangan rekvizitlarni kiriting]." },
  ru: { title: "Политика конфиденциальности — проект", warning: "ВАЖНО: это предварительный текст, не прошедший юридическую проверку. Не используйте его как окончательную политику в production, пока не указаны оператор данных, контакты, сроки хранения, место хранения, основания передачи и порядок обращений субъектов данных.", intro: "Через форму сайта могут обрабатываться имя, контактные данные, выбранная услуга и описание проекта. Цель — ответить на обращение и связаться по проекту.", consent: "Перед отправкой обращения пользователь выражает согласие на использование данных для этой цели. Время согласия фиксируется backend-системой.", rights: "Организация должна указать канал и порядок запросов на доступ, исправление или удаление данных.", retention: "Срок хранения и критерии удаления должны быть утверждены оператором; в текущем проекте срок ещё не определён.", contact: "Наименование, адрес оператора и контакт по вопросам конфиденциальности: [укажите подтверждённые реквизиты]." },
  en: { title: "Privacy notice — draft", warning: "IMPORTANT: this is an unreviewed draft, not a legally approved policy. Do not use it as the final production notice until the data controller, contact details, retention periods, storage location, transfer grounds and data-subject request process are confirmed.", intro: "The website form may process a name, contact details, selected service and project description to respond to the enquiry and discuss the project.", consent: "Before submitting, the user is asked to consent to the use of these details for that purpose. The backend records the consent timestamp.", rights: "The organization must provide a channel and procedure for requests to access, correct or erase personal data.", retention: "The controller must approve retention periods and deletion criteria; no period has yet been defined in this project.", contact: "Data controller name, address and privacy contact: [insert verified details]." }
} satisfies Record<Locale, Record<string, string>>;

export default async function PrivacyPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  if (!locales.includes(raw as Locale)) notFound();
  const locale = raw as Locale;
  const t = copy[locale];
  return <><SiteHeader locale={locale}/><main className="container"><section className="page-hero"><div className="eyebrow">WEBNEXA · PRIVACY</div><h1>{t.title}</h1><p className="lead">{t.warning}</p></section><section className="section"><h2>{locale === "uz" ? "Qanday ma’lumotlar qayta ishlanadi?" : locale === "ru" ? "Какие данные обрабатываются?" : "What data is processed?"}</h2><p>{t.intro}</p><h2>{locale === "uz" ? "Rozilik" : locale === "ru" ? "Согласие" : "Consent"}</h2><p>{t.consent}</p><h2>{locale === "uz" ? "Foydalanuvchi huquqlari" : locale === "ru" ? "Права пользователя" : "User rights"}</h2><p>{t.rights}</p><h2>{locale === "uz" ? "Saqlash muddati" : locale === "ru" ? "Срок хранения" : "Retention"}</h2><p>{t.retention}</p><h2>{locale === "uz" ? "Mas’ul tashkilot" : locale === "ru" ? "Ответственная организация" : "Responsible organization"}</h2><p>{t.contact}</p></section></main><SiteFooter locale={locale}/></>;
}
