# WEBNEXA — Backup, Disaster Recovery va Business Continuity

**Hujjat ID:** WEBNEXA-ARCH-DR-001  
**Holat:** Arxitektura talablari / loyiha hujjati  
**Branch:** `fix/audit-remediation-2026-12`  
**Qamrov:** PostgreSQL, hujjat fayllari, konfiguratsiya va maxfiy kalitlar, ilova xizmatlari, tiklash jarayoni.

## 1. Maqsad

Ushbu hujjat WEBNEXA ma’lumotlarini yo‘qotish, buzilish, infratuzilma uzilishi, ransomware yoki noto‘g‘ri migratsiya holatlarida tiklash va xizmatni davom ettirish talablarini belgilaydi. Hujjat backup tizimi o‘rnatilganini yoki tiklash sinovi bajarilganini anglatmaydi.

## 2. Repozitoriyda aniqlangan joriy holat

Tekshirilgan manbalar: `docker-compose.yml`, `backend/app/db.py`, `backend/alembic.ini`, `README.md`.

- Compose PostgreSQL 16 konteyneri uchun `postgres_data` nomli Docker volume ishlatadi. Bu doimiy saqlash mexanizmi; mustaqil backup yoki off-site nusxa emas.
- API SQLAlchemy async engine orqali `settings.database_url` bilan bazaga ulanadi.
- API konteyneri ishga tushishda `alembic upgrade head` bajaradi. Shu sababli migratsiyadan oldingi backup va rollback/recovery rejasi muhim.
- README ishlab chiqarish bazasi va object storage repozitoriyga ulanmaganini bildiradi.
- Tekshirilgan yo‘llarda `scripts/backup.sh`, `scripts/restore.sh` topilmadi; backup workflow ham tasdiqlanmadi.
- Hujjatlar metadata va versiyalarni qayd etadi, lekin README production object-storage integratsiyasi ulanmaganini bildiradi.

**Xulosa:** repozitoriyda backup borligi isbotlanmadi. Docker volume’ni backup deb hisoblash mumkin emas.

## 3. Tiklash maqsadlari: RPO va RTO

RPO — yo‘qotilishi mumkin bo‘lgan maksimal ma’lumot davri. RTO — xizmatni tiklash uchun ruxsat etilgan maksimal vaqt.

Hozircha biznes egasi tasdiqlagan RPO/RTO qiymatlari mavjudligi aniqlanmadi. Quyidagi qiymatlar majburiy qaror emas, rejalashtirish uchun taklif etiladigan boshlang‘ich darajalardir:

| Tizim | Taklif etiladigan RPO | Taklif etiladigan RTO |
|---|---:|---:|
| PostgreSQL asosiy ma’lumotlar | 1 soat | 4 soat |
| Hujjat/object storage | 24 soat yoki versiyalash | 8 soat |
| WEB/API xizmatlari | Koddan qayta tiklash | 4 soat |
| Monitoring va loglar | 24 soat | 24 soat |

Ishga tushirishdan oldin biznes egasi ushbu maqsadlarni tasdiqlashi yoki almashtirishi shart. PITR talab qilinsa, WAL arxivlash va doimiy saqlash alohida sozlanadi.

## 4. Backup siyosati

### 4.1 PostgreSQL

- Kunlik mantiqiy backup: `pg_dump` custom formatida.
- Muhim biznes operatsiyalari uchun RPO 1 soat tasdiqlansa, WAL arxivlash va Point-in-Time Recovery (PITR) joriy etilsin.
- Backup fayllari shifrlansin; shifrlash kalitlari backup fayllaridan alohida, nazoratli secret manager’da saqlansin.
- Nusxalar production serverdan tashqaridagi alohida hisob/region yoki mustaqil storage’da saqlansin.
- Kamida bitta immutable yoki o‘zgartirib bo‘lmaydigan nusxa ransomware xavfiga qarshi saqlansin.
- Backup jarayoni exit code, fayl hajmi, checksum va sana bo‘yicha tekshirilsin. Faqat fayl yaratilgani muvaffaqiyat mezoni emas.

### 4.2 Object storage va hujjatlar

- Object storage tanlangach, versioning va lifecycle siyosati yoqilsin.
- Hujjat obyektlari va DB metadata o‘rtasidagi moslik saqlansin.
- Fayllar uchun alohida backup/replication va checksum tekshiruvi bo‘lsin.
- Hozirgi repo holatida production object storage ulanmagan; bu bo‘lim target arxitekturadir.

### 4.3 Konfiguratsiya va secrets

- `.env`, JWT secret, DB parollari, SMTP/Telegram tokenlari va boshqa kalitlar Git’ga yoki ochiq backup arxiviga joylanmasin.
- Secret manager yoki shifrlangan offline escrow nusxasidan foydalanilsin.
- Tiklash vaqtida kalitlarni kim olishi va rotatsiya qilishi hujjatlashtirilsin.
- Backup konfiguratsiyasida maxfiy qiymatlar logga chiqarilmasin.

### 4.4 Kod va migratsiyalar

- Git remote repository kodning versiyalangan nusxasidir, lekin DB va yuklangan hujjatlar backup’ini almashtirmaydi.
- Release tag, commit SHA, dependency lockfile va migratsiya versiyasi recovery yozuviga kiritilsin.
- DB backup bilan mos keladigan ilova release’i qayd etilsin.

## 5. Saqlash va retention

Quyidagi jadval — tasdiqlanishi kerak bo‘lgan taklif:

| Nusxa turi | Taklif etiladigan retention |
|---|---|
| Soatlik WAL/PITR segmentlari | 7 kun |
| Kunlik DB backup | 30 kun |
| Haftalik backup | 12 hafta |
| Oylik backup | 12 oy |

Retention shaxsiy ma’lumotlar bo‘yicha qonuniy saqlash va o‘chirish talablariga muvofiqlashtirilsin. Huquqiy talablar tasdiqlanmaguncha muddatlar yakuniy siyosat hisoblanmaydi.

## 6. Tiklash runbook’i

1. Hodisani qayd etish, mas’ul incident lead tayinlash va zarar ko‘lamini aniqlash.
2. Zararlangan muhitga yozishni to‘xtatish yoki uni izolyatsiya qilish; dalillarni saqlash.
3. Oxirgi sog‘lom backup, WAL/PITR nuqtasi va tegishli release commit’ini tanlash.
4. Toza, izolyatsiyalangan muhit tayyorlash; secrets’ni nazoratli tiklash yoki rotatsiya qilish.
5. PostgreSQL’ni tanlangan backup/PITR nuqtasidan tiklash.
6. Object storage nusxalarini tiklash va fayl checksum’larini tekshirish.
7. Migratsiya holatini tekshirish; mos kelmaydigan ilova versiyasini ishga tushirmaslik.
8. Xizmatlarni tartib bilan yoqish: DB → API → worker → web → tashqi integratsiyalar.
9. Health/readiness, login, CRM, loyiha, moliya va hujjat oqimlari bo‘yicha smoke-test o‘tkazish.
10. Ma’lumotlar yaxlitligi, yozuvlar soni, moliyaviy summalar va audit izlarini tekshirish.
11. Biznes egasi tasdig‘idan keyin trafikni qayta ochish.
12. Hodisa, yo‘qotilgan vaqt, tiklash davomiyligi va keyingi choralarni qayd etish.

## 7. Tiklash tartibi va bog‘liqliklar

| Tartib | Komponent | Tiklash sharti |
|---:|---|---|
| 1 | Secrets va infratuzilma konfiguratsiyasi | Ishonchli, tekshirilgan nusxa |
| 2 | PostgreSQL | Backup/PITR va migratsiya mosligi |
| 3 | Object storage | DB metadata bilan moslik |
| 4 | API | DB va secrets sog‘lom |
| 5 | Worker | Queue/DB bog‘liqligi tekshirilgan |
| 6 | Web frontend | API endpoint va TLS tayyor |
| 7 | Email/Telegram va boshqa integratsiyalar | Tokenlar rotatsiya qilingan, ruxsatlar tekshirilgan |

## 8. Avariya ssenariylari

- **Server yoki disk ishdan chiqishi:** off-site backup’dan yangi hostga tiklash.
- **DB ma’lumotlari buzilishi:** oxirgi sog‘lom backup va zarur bo‘lsa PITR.
- **Ransomware yoki hisob buzilishi:** muhitni izolyatsiya qilish, immutable nusxadan toza muhitga tiklash, barcha credential’larni rotatsiya qilish.
- **Noto‘g‘ri migratsiya/release:** yozuvlarni tekshirish, backup’dan tiklash yoki sinovdan o‘tgan forward-fix; production’da ko‘r-ko‘rona downgrade qilmaslik.
- **Object storage yo‘qolishi:** versiyalangan/replicated nusxadan tiklash, DB metadata bilan reconcile qilish.
- **Tashqi provayder uzilishi:** navbatga qo‘yish yoki vaqtinchalik cheklangan rejim; xabarlarni yo‘qotmaslik va takroriy jo‘natishni nazorat qilish.

## 9. Business Continuity

- Hodisa rahbari, texnik tiklash mas’uli, biznes egasi va mijozlar bilan aloqa mas’uli belgilanadi.
- Mijozlarga holat, xizmat cheklovi va keyingi yangilanish vaqti aniq xabar qilinadi.
- Tiklash davomida yangi buyurtmalar yoki moliyaviy amallar vaqtincha to‘xtatilishi mumkin; qo‘lda bajarilgan amallar keyinchalik audit bilan kiritiladi.
- To‘lovlar, invoice va payment yozuvlari tiklangach, takroriy yozuv va nomuvofiqliklar tekshiriladi.
- Kontaktlar ro‘yxati, provayder eskalatsiya yo‘li va favqulodda qaror vakolatlari alohida, yangilanadigan runbook’da saqlanadi.

## 10. Sinov va nazorat

- Har kuni backup job natijasi avtomatik tekshirilsin va xatolik bo‘lsa mas’ullarga alert yuborilsin.
- Har oy izolyatsiyalangan muhitga restore-test bajarilsin.
- Har chorakda to‘liq disaster-recovery mashqi o‘tkazilsin.
- Sinovda real RPO/RTO o‘lchansin; natijalar qayd etilsin.
- Restore test muvaffaqiyatli bo‘lmaguncha backup’ni tiklashga yaroqli deb hisoblamaslik kerak.
- Backup hisobiga kirish MFA, least privilege va audit bilan himoyalansin.

## 11. Qabul mezonlari

- [ ] Tasdiqlangan RPO/RTO mavjud.
- [ ] PostgreSQL backup jadvali va off-site nusxa ishlaydi.
- [ ] Backup shifrlangan, checksum bilan tekshiriladi.
- [ ] WAL/PITR kerak bo‘lsa sozlangan va sinovdan o‘tgan.
- [ ] Object storage backup/versiyalash mavjud.
- [ ] Secrets backup’i xavfsiz va alohida.
- [ ] Restore runbook amalda bajarilgan.
- [ ] Oylik restore-test va choraklik DR mashqi kalendarga kiritilgan.
- [ ] Alerting va mas’ul shaxslar tayinlangan.
- [ ] Tiklashdan keyingi biznes smoke-test va ma’lumotlar reconciliation tasdiqlangan.

## 12. Ochiq qarorlar

1. Biznes egasi RPO/RTO’ni tasdiqlashi.
2. Off-site backup provayderi va regionini tanlash.
3. PITR/WAL arxivlash zaruratini belgilash.
4. Object storage provayderi va retention siyosatini tanlash.
5. Backup uchun mas’ul shaxslar va favqulodda aloqa tartibini belgilash.
6. Shaxsiy ma’lumotlar retention/deletion talablarini huquqiy ko‘rib chiqish.

## 13. Amalga oshirish chegarasi

Ushbu commit faqat arxitektura hujjatini qo‘shadi. Backup script, cron/systemd job, storage bucket, encryption key, monitoring alert, server sozlamasi yoki production restore bajarilmagan. Hech qanday server, DB, DNS yoki hosting o‘zgartirilmagan.
