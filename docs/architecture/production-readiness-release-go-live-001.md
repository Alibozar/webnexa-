# WEBNEXA — Production Readiness, Release Management va Go-Live Architecture

**Hujjat ID:** WEBNEXA-ARCH-REL-001  
**Holat:** Release governance va production readiness talablari  
**Branch:** `fix/audit-remediation-2026-12`  
**Maqsad:** WEBNEXA’ni production muhitiga xavfsiz chiqarishdan oldingi majburiy tekshiruv va ruxsat jarayoni.

## 1. Muhim qoida

GitHub branch’iga hujjat yoki kod qo‘shilishi production-ready degani emas. Build, test, security review, staging va real deployment tekshiruvlari bajarilmaguncha release tasdiqlangan deb e’lon qilinmaydi. Ushbu hujjatning o‘zi deploy qilmaydi va hech qanday production xizmatini yoqmaydi.

## 2. Joriy holat — tekshirilgan dalillar

Tekshirilgan manbalar: `README.md`, `docker-compose.yml`, `package.json`, `backend/requirements.txt`, `backend/app/core/security.py`, `backend/app/core/config.py` va mavjud architecture hujjatlari.

- Frontend: Next.js 16 / React 19; package scripts’da build, start va lint mavjud.
- Backend: FastAPI, SQLAlchemy async, PostgreSQL, Alembic.
- Compose: PostgreSQL, API, worker va web xizmatlari mavjud; DB healthcheck ko‘rsatilgan.
- API konteyneri start paytida Alembic migratsiyasini bajaradi.
- JWT secret production’da kamida 32 belgili random qiymat bo‘lishi talab qilinadi; config default’i bo‘sh.
- README production DB, payment gateway, email/Telegram account va object storage ulanmaganini bildiradi.
- README privacy notice, data-controller, retention/deletion, lawful basis va O‘zbekiston shaxsiy ma’lumotlar talablarini tekshirmasdan public production lead submission’ni yoqmaslikni belgilaydi.
- README legal contract templates/signature provider, worker supervision, alerting, operator audit trail, abuse rate limits va comprehensive automated tests hali outstanding ekanini bildiradi.
- `package.json` da test script yoki frontend test runner ko‘rsatilmagan.
- `backend/requirements.txt` da pytest ko‘rsatilmagan.
- Avvalgi QA auditida `.github/workflows/ci.yml` va `.github/workflows/tests.yml` topilmagan; CI pipeline mavjudligi tasdiqlanmagan.
- Backup arxitekturasi hujjatlashtirilgan, ammo amaldagi backup job va restore-test tasdiqlanmagan.
- Capacity hujjati mavjud, lekin real load-test/benchmark natijalari yo‘q.

## 3. Release bosqichlari

1. **Scope freeze:** release tarkibi, commit SHA, versiya va known issues tasdiqlanadi.
2. **Source review:** code review, dependency review, secret scan va migration review.
3. **Automated checks:** frontend lint/build, backend static checks, unit/integration/security tests.
4. **Staging deployment:** production’ga o‘xshash, lekin alohida test ma’lumotlari bilan.
5. **Acceptance testing:** biznes oqimlari, Uzbek/Russian/English, mobil responsive va accessibility.
6. **Security/privacy approval:** RBAC/BOLA, personal data, secrets, upload, webhook va audit.
7. **Operational readiness:** backup/restore, monitoring, alerts, incident va rollback runbook.
8. **Go/No-Go:** mas’ullar imzolagan release qarori.
9. **Controlled production rollout:** maintenance window, migration sequencing, deploy va smoke tests.
10. **Post-release observation:** xatolar, latency, worker, DB va biznes ko‘rsatkichlarini kuzatish.

## 4. Majburiy release gate’lari

### Gate A — Source va build
- [ ] Release commit SHA va tag qayd etilgan.
- [ ] Frontend dependency lockfile mavjud va build reproducible.
- [ ] Backend dependency versions pin/lock strategiyasi tasdiqlangan.
- [ ] Frontend lint va production build muvaffaqiyatli bajarilgan.
- [ ] Backend import/type/static checks muvaffaqiyatli bajarilgan.
- [ ] Docker image build tekshirilgan.
- [ ] Critical/high dependency vulnerabilities yo‘q yoki risk owner tomonidan yozma qabul qilingan.
- [ ] Git history va build artifact’larda secrets yo‘q.

### Gate B — Tests va biznes oqimlari
- [ ] Unit, integration va API contract testlar bajarilgan.
- [ ] Auth, RBAC, client/project isolation va BOLA testlari o‘tgan.
- [ ] CRM lead → client → project oqimi tekshirilgan.
- [ ] Quote → invoice → payment oqimi va idempotency tekshirilgan.
- [ ] Document metadata, upload validation va download access tekshirilgan.
- [ ] Notification opt-in, verification, retry va worker behavior tekshirilgan.
- [ ] Uzbek/Russian/English kontent va locale routing tekshirilgan.
- [ ] Mobil va desktop viewport’larda asosiy sahifalar tekshirilgan.
- [ ] Error/empty/loading state va form validation tekshirilgan.

### Gate C — Security va privacy
- [ ] Production JWT/DB/SMTP/Telegram secrets secret manager yoki himoyalangan environment’da.
- [ ] MFA/privileged access siyosati va admin account’lar ko‘rib chiqilgan.
- [ ] Har bir protected endpoint server-side authorization testidan o‘tgan.
- [ ] Rate limiting atomik va concurrency testidan o‘tgan.
- [ ] CORS faqat tasdiqlangan production origin’lar.
- [ ] HTTPS/TLS, security headers va reverse proxy sozlamalari tekshirilgan.
- [ ] Upload MIME/content validation, size limit va malware scanning strategiyasi tasdiqlangan.
- [ ] Privacy notice, data controller, lawful basis, retention/deletion va data-subject request jarayoni huquqiy ko‘rib chiqilgan.
- [ ] O‘zbekiston shaxsiy ma’lumotlar talablari, hosting/transfer joylashuvi va zarur ro‘yxatga olish majburiyatlari vakolatli mutaxassis tomonidan tekshirilgan.
- [ ] Privacy notice tasdiqlanmaguncha public production lead intake yoqilmaydi.

### Gate D — Data, backup va migration
- [ ] Production DB alohida muhitda yaratilgan va access cheklangan.
- [ ] Migration’lar staging’da production’ga o‘xshash snapshot bilan sinovdan o‘tgan.
- [ ] Migration’dan oldin tekshirilgan backup olingan.
- [ ] Backup off-site va encrypted.
- [ ] Restore drill muvaffaqiyatli, natija dalillari saqlangan.
- [ ] DB migration rollback yoki forward-fix rejasi yozilgan.
- [ ] Object storage tanlangan, access policy/versioning va backup tekshirilgan.
- [ ] Mijoz va moliya ma’lumotlari integrity check’dan o‘tgan.

### Gate E — Operations
- [ ] API, web, DB va worker health/readiness tekshiruvi mavjud.
- [ ] Centralized logs, metrics, dashboards va actionable alerts ishlaydi.
- [ ] Worker supervision va restart policy tekshirilgan.
- [ ] Incident owner, escalation contacts va support process tayinlangan.
- [ ] RPO/RTO biznes tomonidan tasdiqlangan.
- [ ] Rollback runbook staging’da mashq qilingan.
- [ ] Capacity/load test natijalari SLO’ga mos.
- [ ] Domain, DNS, TLS va hosting egasi/mas’uliyati tasdiqlangan.

### Gate F — Business approval
- [ ] Xizmatlar va narxlar egasi tomonidan tasdiqlangan.
- [ ] Portfolio demo konseptlari real mijoz ishlari sifatida noto‘g‘ri ko‘rsatilmagan.
- [ ] Shartnoma, to‘lov va qaytarish shartlari tasdiqlangan.
- [ ] Support va mijozga javob berish tartibi tayyor.
- [ ] Release owner va biznes egasi Go/No-Go qarorini yozma tasdiqlagan.

## 5. Migration va deploy xavfsizligi

- Production DB migration’larini ilova start command’iga ko‘r-ko‘rona bog‘lab qo‘ymaslik; deploy pipeline’da alohida, nazoratli migration step ko‘rib chiqilsin.
- Expand/contract migration usuli qo‘llansin: avval backward-compatible schema, keyin app rollout, so‘ng eski ustun/formatni keyingi release’da olib tashlash.
- Migration’dan oldin backup va restore readiness tekshirilsin.
- Bir vaqtning o‘zida bir nechta API replica migration’ni parallel boshlamasligi ta’minlansin.
- Release oldidan maintenance window va rollback qaror egasi belgilanadi.
- Production secrets log, shell history, issue va chatga chiqarilmaydi.
- Birinchi release’da kichik trafik/cheklangan foydalanuvchi bilan canary yoki staged rollout afzal.

## 6. Go/No-Go qaror jadvali

| Holat | Qaror |
|---|---|
| Barcha majburiy gate’lar o‘tgan, dalillar bor | Go — vakolatli tasdiq bilan |
| Critical/high security yoki data integrity muammosi bor | No-Go |
| Backup/restore tekshirilmagan | No-Go |
| Privacy/legal approval yo‘q va shaxsiy ma’lumot yig‘iladi | No-Go |
| Build/test dalillari yo‘q | No-Go |
| Faqat low-risk kamchiliklar qolgan | Risk owner yozma qabul qilsa shartli Go |

Go/No-Go qarori release commit SHA, vaqt, muhit, mas’ullar va ochiq risklar bilan qayd etilsin.

## 7. Rollback va post-release

Rollback faqat oldindan sinovdan o‘tgan, DB schema bilan mos strategiya bo‘lsa bajariladi. Destructive migration’dan keyin eski image’ni qaytarish ma’lumotlarni buzishi mumkin; zarur holatda restore yoki forward-fix tanlanadi.

Deploy’dan keyingi tekshiruvlar:
- Homepage, services, pricing, portfolio, contact.
- API health, authentication va role-specific access.
- Lead intake (faqat privacy approval bo‘lsa).
- CRM/project/finance read-write flows.
- Worker queue va notification delivery.
- DB error, 5xx, p95 latency, CPU/RAM/disk.
- Loglarda secret yoki shaxsiy ma’lumot sizib chiqmaganligi.

## 8. Hozirgi release holati

**Joriy xulosa: NO-GO — production release tasdiqlanmagan.**

Sabablar: production integratsiyalar ulanmagan; comprehensive automated tests va CI dalillari yo‘q; backup/restore amaliyoti tasdiqlanmagan; privacy/legal approval ochiq; monitoring/worker supervision yetarli emas; load-test natijalari yo‘q. Bu xulosa repo dalillariga asoslangan va kelajakdagi tekshiruv natijalari bilan yangilanishi kerak.

## 9. Release evidence pack

Har bir release uchun quyidagilar bir joyda saqlansin:
- commit SHA, tag va build artifact digest;
- CI/test/build report’lari;
- dependency/security scan report;
- migration review va staging evidence;
- backup/restore drill evidence;
- load-test va SLO report;
- privacy/legal/business approval;
- deployment log, smoke test va rollback record;
- incident/known-issues ro‘yxati.

## 10. Amalga oshirish chegarasi

Ushbu commit faqat release readiness hujjatini qo‘shadi. Build, test, security scan, staging, migration, production deploy, DNS/TLS, secrets yoki backup ishga tushirilmadi. PR #1 draft holatida qoladi; merge yoki production action uchun alohida ruxsat kerak.
