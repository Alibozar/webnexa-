'use client';
import { useState } from 'react';
import { ArrowRight, ArrowUpRight, Check, ChevronDown, Code2, Layers3, ShoppingCart, Smartphone, Workflow, ShieldCheck, Zap, Menu, X, Globe2, Sparkles } from 'lucide-react';

type Lang = 'UZ'|'RU'|'EN';
const copy = {
 UZ:{nav:['Xizmatlar','Yechimlar','Portfolio','Biz haqimizda'],cta:'Loyiha boshlash',eyebrow:'RAQAMLI KELAJAKNI QURAMIZ',headline:'Biznesingiz uchun\nkeyingi bosqich.',sub:'Strategiya, dizayn va muhandislikni birlashtirib, biznesingizni oldinga olib chiqadigan raqamli mahsulotlar yaratamiz.',explore:'Xizmatlarimiz',contact:'Biz bilan bog‘laning',trusted:'G‘oyadan natijagacha — bitta texnologik hamkor',services:'Biz nimalar yaratamiz',servicesSub:'Biznes muammolarini puxta o‘ylangan raqamli mahsulotlarga aylantiramiz.',solutions:'Biznesingiz o‘sishi uchun texnologiya',solutionsSub:'Har bir yechim xavfsizlik, kengayish va real biznes qiymatini hisobga olgan holda ishlab chiqiladi.',work:'Natijaga yo‘naltirilgan yondashuv',workSub:'Shaffof jarayon, aniq bosqichlar va o‘lchanadigan natijalar.',start:'Keyingi loyihangizni birga boshlaylik',startSub:'Maqsadingizni ayting. Biz uni amalga oshirish yo‘lini ishlab chiqamiz.',send:'So‘rov yuborish',name:'Ismingiz',email:'Email yoki telefon',message:'Loyihangiz haqida qisqacha',footer:'Raqamli mahsulotlar. Puxta muhandislik. O‘sishga yo‘naltirilgan.'},
 RU:{nav:['Услуги','Решения','Портфолио','О компании'],cta:'Начать проект',eyebrow:'СОЗДАЁМ ЦИФРОВОЕ БУДУЩЕЕ',headline:'Следующий уровень\nдля вашего бизнеса.',sub:'Объединяем стратегию, дизайн и инженерную экспертизу, чтобы создавать цифровые продукты для роста вашего бизнеса.',explore:'Наши услуги',contact:'Связаться с нами',trusted:'От идеи до результата — один технологический партнёр',services:'Что мы создаём',servicesSub:'Превращаем бизнес-задачи в продуманные цифровые продукты.',solutions:'Технологии для роста бизнеса',solutionsSub:'Каждое решение создаётся с учётом безопасности, масштабирования и реальной ценности.',work:'Подход, ориентированный на результат',workSub:'Прозрачный процесс, понятные этапы и измеримые результаты.',start:'Давайте создадим ваш следующий проект',startSub:'Расскажите о цели. Мы предложим путь к её реализации.',send:'Отправить запрос',name:'Ваше имя',email:'Email или телефон',message:'Кратко о проекте',footer:'Цифровые продукты. Надёжная инженерия. Рост бизнеса.'},
 EN:{nav:['Services','Solutions','Work','About'],cta:'Start a project',eyebrow:'ENGINEERING THE DIGITAL FUTURE',headline:'Your business,\nready for next.',sub:'We bring strategy, design and engineering together to build digital products that move your business forward.',explore:'Explore services',contact:'Talk to our team',trusted:'One technology partner — from idea to impact',services:'What we build',servicesSub:'Turning business challenges into thoughtful digital products.',solutions:'Technology built for business growth',solutionsSub:'Every solution is designed for security, scale and measurable business value.',work:'A delivery approach built around outcomes',workSub:'Clear communication, defined milestones and measurable progress.',start:'Let’s build what’s next',startSub:'Tell us where you want to go. We’ll help map the way forward.',send:'Send an enquiry',name:'Your name',email:'Email or phone',message:'Tell us about your project',footer:'Digital products. Thoughtful engineering. Business growth.'}
};
const services = [
 {icon:Code2,n:'Web platforms',d:'High-performance corporate websites and custom web applications.',tag:'WEB DEVELOPMENT'},
 {icon:ShoppingCart,n:'E-commerce',d:'Online stores, product catalogues and conversion-focused commerce.',tag:'COMMERCE'},
 {icon:Workflow,n:'Business systems',d:'CRM, ERP and workflow automation tailored to your operations.',tag:'BUSINESS SOFTWARE'},
 {icon:Smartphone,n:'Mobile products',d:'Intuitive mobile experiences for customers and teams.',tag:'MOBILE'},
 {icon:Layers3,n:'Product engineering',d:'Scalable architecture, APIs and integrations for complex products.',tag:'ENGINEERING'},
 {icon:ShieldCheck,n:'Technology support',d:'Continuous improvement, security reviews and reliable maintenance.',tag:'RELIABILITY'}
];
export function Site(){
 const [lang,setLang]=useState<Lang>('UZ'); const [menu,setMenu]=useState(false);
 const [formState,setFormState]=useState<'idle'|'sending'|'success'|'error'>('idle');
 const [formError,setFormError]=useState(''); const t=copy[lang];
 const links=['#services','#solutions','#work','#about'];
 return <main>
  <header className="header"><a className="brand" href="#top"><span className="brand-mark">W<span>.</span></span><span>WEBNEXA<small>DIGITAL STUDIO</small></span></a>
   <nav className="desktop-nav">{t.nav.map((n,i)=><a key={n} href={links[i]}>{n}</a>)}</nav>
   <div className="header-actions"><div className="lang"><Globe2 size={15}/><select aria-label="Language" value={lang} onChange={e=>setLang(e.target.value as Lang)}><option>UZ</option><option>RU</option><option>EN</option></select></div><a className="button button-small" href="#contact">{t.cta}<ArrowUpRight size={15}/></a><button className="mobile-menu" onClick={()=>setMenu(!menu)} aria-label="Toggle menu">{menu?<X/>:<Menu/>}</button></div>
  </header>
  {menu&&<div className="mobile-nav">{t.nav.map((n,i)=><a key={n} href={links[i]} onClick={()=>setMenu(false)}>{n}</a>)}<a href="#contact" onClick={()=>setMenu(false)}>{t.cta}</a></div>}
  <section className="hero" id="top"><div className="hero-grid"></div><div className="hero-content"><div className="eyebrow"><span className="pulse"></span>{t.eyebrow}</div><h1>{t.headline.split('\n').map((x,i)=><span key={i}>{x}{i===0&&<br/>}</span>)}</h1><p className="hero-sub">{t.sub}</p><div className="hero-buttons"><a className="button" href="#contact">{t.cta}<ArrowUpRight size={18}/></a><a className="text-link" href="#services">{t.explore}<ArrowRight size={17}/></a></div><div className="hero-proof"><div className="proof-icon"><Sparkles size={17}/></div><span>{t.trusted}</span></div></div>
   <div className="hero-art" aria-label="Abstract digital network illustration"><div className="orbit orbit-one"></div><div className="orbit orbit-two"></div><div className="orbit orbit-three"></div><div className="core"><div className="core-inner">W<span>.</span></div></div><div className="float-card card-code"><Code2 size={17}/><span>Clean code</span><i></i></div><div className="float-card card-sec"><ShieldCheck size={17}/><span>Secure by design</span></div><div className="float-card card-scale"><Zap size={17}/><span>Built to scale</span></div><div className="node node-a"></div><div className="node node-b"></div><div className="node node-c"></div></div>
   <div className="hero-bottom"><span>INDEPENDENT DIGITAL PARTNER</span><span>STRATEGY · DESIGN · ENGINEERING</span><span>UZBEKISTAN / WORLDWIDE</span></div>
  </section>
  <section className="trust-strip"><span>BUILT FOR AMBITIOUS TEAMS</span><div><b>STARTUPS</b><b>SMALL & MID-SIZE</b><b>ENTERPRISE</b><b>PUBLIC SECTOR</b></div></section>
  <section className="section services" id="services"><div className="section-head"><div><div className="kicker">01 / CAPABILITIES</div><h2>{t.services}</h2></div><p>{t.servicesSub}</p></div><div className="service-grid">{services.map((s,i)=><article className="service-card" key={s.n}><div className="service-top"><span>0{i+1}</span><s.icon size={23}/></div><div className="service-tag">{s.tag}</div><h3>{s.n}</h3><p>{s.d}</p><a href="#contact" aria-label={`Enquire about ${s.n}`}><ArrowUpRight size={19}/></a></article>)}</div></section>
  <section className="solutions" id="solutions"><div className="solution-visual"><div className="visual-window"><div className="window-bar"><i></i><i></i><i></i><span>webnexa / digital systems</span></div><div className="visual-layout"><div className="visual-sidebar"><b>W.</b><i></i><i></i><i></i><i></i></div><div className="visual-main"><div className="visual-title"></div><div className="visual-stats"><i></i><i></i><i></i></div><div className="visual-chart"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div><div className="visual-lines"><i></i><i></i><i></i></div></div></div></div><div className="visual-badge"><Check size={15}/> ENGINEERED TO PERFORM</div></div><div className="solution-copy"><div className="kicker">02 / OUR APPROACH</div><h2>{t.solutions}</h2><p>{t.solutionsSub}</p><ul><li><Check/>Architecture designed to scale</li><li><Check/>Security and performance from day one</li><li><Check/>Clear ownership and maintainable code</li><li><Check/>A long-term technology partnership</li></ul><a className="text-link" href="#contact">{t.contact}<ArrowUpRight size={17}/></a></div></section>
  <section className="section process" id="work"><div className="section-head"><div><div className="kicker">03 / DELIVERY</div><h2>{t.work}</h2></div><p>{t.workSub}</p></div><div className="process-grid">{[{n:'01',t:'Discover',d:'Understand your goals, users and business constraints.'},{n:'02',t:'Define',d:'Shape the scope, architecture and delivery roadmap.'},{n:'03',t:'Build',d:'Design, develop and validate in focused iterations.'},{n:'04',t:'Launch & grow',d:'Release, measure and continuously improve.'}].map(x=><div className="process-item" key={x.n}><span>{x.n}</span><div className="process-line"></div><h3>{x.t}</h3><p>{x.d}</p></div>)}</div></section>
  <section className="about-band" id="about"><div className="kicker">04 / WEBNEXA</div><h2>Technology should make<br/><em>business better.</em></h2><p>We are building a technology partner focused on useful products, thoughtful execution and lasting relationships.</p><a href="#contact" className="button button-light">{t.contact}<ArrowUpRight size={17}/></a></section>
  <section className="contact section" id="contact"><div className="contact-copy"><div className="kicker">05 / LET’S TALK</div><h2>{t.start}</h2><p>{t.startSub}</p><div className="contact-note"><div className="note-icon"><ArrowUpRight/></div><div><b>Have a project in mind?</b><span>Share a few details and our team will follow up.</span></div></div></div><form className="contact-form" onSubmit={async e=>{
    e.preventDefault(); setFormState('sending'); setFormError('');
    const form=e.currentTarget; const data=new FormData(form);
    const apiBase=process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
    try {
      const response=await fetch(`${apiBase}/api/v1/leads`,{method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({name:String(data.get('name')||''),contact:String(data.get('contact')||''),
          message:String(data.get('message')||''),language:lang,website:String(data.get('website')||'')})});
      const result=await response.json();
      if(!response.ok) throw new Error(result.detail || 'Request could not be sent.');
      setFormState('success'); form.reset();
    } catch(err) {
      setFormState('error');
      setFormError(err instanceof Error ? err.message : 'Unable to send your request.');
    }
  }}>
    <label>{t.name}<input required minLength={2} maxLength={120} name="name" placeholder="John Smith"/></label>
    <label>{t.email}<input required maxLength={254} name="contact" placeholder="name@company.com or +998..."/></label>
    <label>{t.message}<textarea required minLength={10} maxLength={5000} name="message" rows={4} placeholder="What would you like to build?"/></label>
    <label className="website-honeypot" aria-hidden="true">Website<input tabIndex={-1} autoComplete="off" name="website"/></label>
    <button className="button" type="submit" disabled={formState==='sending'}>{formState==='sending'?'Sending…':formState==='success'?'Request received':t.send}{formState==='success'?<Check size={18}/>:<ArrowUpRight size={18}/>}</button>
    {formState==='success'&&<small role="status">Thank you. Your enquiry has been received.</small>}
    {formState==='error'&&<small role="alert">{formError || 'Please try again later.'}</small>}
    <small>Submitting this form sends your enquiry to the WEBNEXA API.</small>
  </form></section>
  <footer className="footer"><div className="footer-main"><a className="brand brand-footer" href="#top"><span className="brand-mark">W<span>.</span></span><span>WEBNEXA<small>DIGITAL STUDIO</small></span></a><p>{t.footer}</p><a className="back-top" href="#top">BACK TO TOP ↑</a></div><div className="footer-bottom"><span>© {new Date().getFullYear()} WEBNEXA. ALL RIGHTS RESERVED.</span><span>BUILT WITH PURPOSE.</span><span>UZ · RU · EN</span></div></footer>
 </main>
}
