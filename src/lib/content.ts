export const locales = ["uz", "ru", "en"] as const;
export type Locale = (typeof locales)[number];

export const messages = {
  uz: { nav: ["Xizmatlar", "Narxlar", "Portfolio", "Biz haqimizda", "Aloqa"], cta: "Loyihani boshlash", eyebrow: "WEB-STUDIYA · DIZAYN · IT YECHIMLAR", heroTitle: "Biznesingiz uchun raqamli yechimlar", heroText: "Korporativ saytlar, internet-do‘konlar, CRM va individual web-ilovalarni professional tarzda ishlab chiqamiz.", servicesTitle: "Asosiy xizmatlarimiz", servicesText: "Biznesingiz ehtiyojiga mos, aniq vazifa va natijaga yo‘naltirilgan yechimlar.", pricingTitle: "Shaffof narxlar", pricingText: "Yakuniy narx loyiha talablari va kelishilgan ish hajmi asosida belgilanadi.", contactTitle: "Loyihangizni muhokama qilamiz", contactText: "Vazifangizni qisqacha yozing. Jamoa murojaatingizni ko‘rib chiqadi.", footer: "Raqamli g‘oyalarni ishlaydigan yechimlarga aylantiramiz." },
  ru: { nav: ["Услуги", "Цены", "Портфолио", "О нас", "Контакты"], cta: "Начать проект", eyebrow: "ВЕБ-СТУДИЯ · ДИЗАЙН · IT-РЕШЕНИЯ", heroTitle: "Цифровые решения для вашего бизнеса", heroText: "Разрабатываем корпоративные сайты, интернет-магазины, CRM и индивидуальные веб-приложения.", servicesTitle: "Наши основные услуги", servicesText: "Практичные решения под задачи и цели вашего бизнеса.", pricingTitle: "Прозрачные цены", pricingText: "Итоговая стоимость зависит от требований и согласованного объёма работ.", contactTitle: "Обсудим ваш проект", contactText: "Кратко опишите задачу, и команда рассмотрит запрос.", footer: "Превращаем цифровые идеи в работающие решения." },
  en: { nav: ["Services", "Pricing", "Portfolio", "About", "Contact"], cta: "Start a project", eyebrow: "WEB STUDIO · DESIGN · IT SOLUTIONS", heroTitle: "Digital solutions for your business", heroText: "We build corporate websites, online stores, CRM systems and custom web applications.", servicesTitle: "Our core services", servicesText: "Practical digital products shaped around your business goals.", pricingTitle: "Transparent pricing", pricingText: "Final pricing depends on requirements and the agreed scope of work.", contactTitle: "Let’s discuss your project", contactText: "Briefly describe your needs. Our team will review your enquiry.", footer: "Turning digital ideas into working solutions." }
} satisfies Record<Locale, Record<string, string | string[]>>;

export const services = [
  { icon: "◫", title: "Landing page", description: "Mahsulot yoki xizmat uchun tez va samarali sahifa." },
  { icon: "▤", title: "Korporativ sayt", description: "Kompaniyangiz xizmatlari va imijini taqdim etish." },
  { icon: "▱", title: "Internet-do‘kon", description: "Katalog, savat va buyurtma jarayonlari." },
  { icon: "⌘", title: "CRM va web-ilovalar", description: "Biznes jarayonlarini raqamlashtirish va avtomatlashtirish." }
];

export const localizedServices: Record<Locale, { icon: string; title: string; description: string }[]> = {
  uz: services,
  ru: [
    { icon: "◫", title: "Лендинг", description: "Эффективная страница для продукта или услуги." },
    { icon: "▤", title: "Корпоративный сайт", description: "Представление компании, её услуг и бренда." },
    { icon: "▱", title: "Интернет-магазин", description: "Каталог, корзина и оформление заказов." },
    { icon: "⌘", title: "CRM и веб-приложения", description: "Цифровизация и автоматизация бизнес-процессов." }
  ],
  en: [
    { icon: "◫", title: "Landing page", description: "A focused page for a product, service or campaign." },
    { icon: "▤", title: "Corporate website", description: "Present your company, services and brand online." },
    { icon: "▱", title: "Online store", description: "Product catalogue, cart and order workflows." },
    { icon: "⌘", title: "CRM and web applications", description: "Digitize and automate your business processes." }
  ]
};

export const packages = [
  { name: "Boshlang‘ich", price: "3.5 mln+", detail: "Landing page, 1 til" },
  { name: "Standart", price: "7 mln+", detail: "Korporativ sayt, 5–10 sahifa" },
  { name: "Professional", price: "12 mln+", detail: "Internet-do‘kon, to‘lovlar alohida" },
  { name: "Enterprise", price: "25 mln+", detail: "CRM, ERP va maxsus yechimlar" }
];

export const localizedPackages: Record<Locale, { name: string; price: string; detail: string }[]> = {
  uz: packages,
  ru: [
    { name: "Старт", price: "от 3,5 млн", detail: "Лендинг, 1 язык" },
    { name: "Стандарт", price: "от 7 млн", detail: "Корпоративный сайт, 5–10 страниц" },
    { name: "Профессиональный", price: "от 12 млн", detail: "Интернет-магазин, платежи отдельно" },
    { name: "Enterprise", price: "от 25 млн", detail: "CRM, ERP и индивидуальные решения" }
  ],
  en: [
    { name: "Starter", price: "from 3.5m UZS", detail: "Landing page, 1 language" },
    { name: "Standard", price: "from 7m UZS", detail: "Corporate website, 5–10 pages" },
    { name: "Professional", price: "from 12m UZS", detail: "Online store, payment fees separate" },
    { name: "Enterprise", price: "from 25m UZS", detail: "CRM, ERP and custom solutions" }
  ]
};
