# WEBNEXA — 1-bosqich repository auditi

**Sana:** 2026-12-31  
**Repository:** https://github.com/Alibozar/webnexa-  
**Branch:** main  
**Tekshiruv turi:** Read-only inventarizatsiya va manba-kod auditi  
**Tekshirilgan commit (audit boshlanishida):** 508f4e27ac39e5f0428e141c60958c1af2b17523

## 1. Qisqa xulosa

Repository mavjud va GitHub orqali o'qildi. Daraxt rekursiv tekshirildi: 61 ta blob/fayl va 60 ta katalog qaytdi; API javobida `truncated=false`. Ko'rilgan kod bazasi hozircha WEBNEXA web-studio mahsulotining to'liq sayti yoki CRM'i emas. U asosan mijoz hisob-kitobi/jurnal yozuvlari uchun transactional outbox va posting nazoratlari bo'yicha Python prototip/modullar hamda testlardan iborat.

**Joriy holat:** web-studio platformasi sifatida tayyor emas. Mavjud backend kodini saqlash, uning qaysi qismi qayta foydalanilishini keyingi texnik dizayn bosqichida hal qilish kerak.

## 2. Repository inventarizatsiyasi

- Default branch: `main`.
- Repository public, arxivlanmagan, GitHub API bo'yicha push huquqi mavjud.
- GitHub repo metadata til maydoni: Python.
- 61 ta fayl va 60 ta katalog.
- Yuqori darajadagi tuzilmalar: `.github/`, `backend/`, `docs/`, `phase21/`–`phase25/`, `phase27/`–`phase34/`.
- Phase 26 nomli katalog yo'q; unga tegishli hujjat `docs/PHASE-26-CUSTOMER-TRANSACTION-ORCHESTRATION.md` mavjud.
- Root `README.md` faqat “WEBNEXA Phase 26” haqida qisqa izoh beradi va repositoryning bugungi ko'lamini tushuntirmaydi.

## 3. Aniqlangan texnik tarkib

### Mavjud kod yo'nalishlari
- Python backend modullari: customer transaction orchestration, journal controls, operational posting, ledger integration, SQLAlchemy outbox repository, outbox worker va runtime.
- PostgreSQL uchun SQLAlchemy ORM va Alembic migratsiya fayllari.
- Transactional outbox, idempotency, retry, lease recovery va dead-letter holatlari.
- Unit/contract testlari va PostgreSQL integration test kit.
- GitHub Actions workflow: `.github/workflows/phase32-postgres-outbox-ci.yml`.

### Ushbu auditda topilmagan (repository daraxtida)
- Web frontend manbalari va frontend package manifesti (masalan, `package.json`).
- Sayt sahifalari, UI komponentlari, dizayn tizimi va tarjima kataloglari.
- Backend ilovasining aniq ishga tushirish entrypointi va web framework konfiguratsiyasi.
- To'liq CRM domain modullari: lead, customer, order, project, task, employee, quote, contract, invoice, payment, expense va RBAC.
- Asosiy production dependency manifesti, to'liq Alembic konfiguratsiyasi va migratsiya muhiti.
- Production Dockerfile/compose, deployment manifestlari, monitoring va backup/restore konfiguratsiyasi.
- `.env.example` va konfiguratsiya hujjatlari.

Bu elementlar repositoryda umuman boshqa joyda mavjud emasligini emas, tekshirilgan `main` daraxtida topilmaganini bildiradi.

## 4. Muhim topilmalar va xavflar

| ID | Daraja | Topilma | Ta'siri |
|---|---|---|---|
| R-01 | Critical | Repositoryda web-studio frontend va sayt sahifalari ko'rinmaydi. | Mijozlar foydalanadigan sayt hozirgi koddan ishga tushmaydi. |
| R-02 | Critical | CRM va uning asosiy biznes modullari topilmadi. | Buyurtma, mijoz va moliyani to'liq boshqarish talabi bajarilmagan. |
| R-03 | High | Root README eskirgan/tor doiradagi Phase 26 tavsifi. | Yangi dasturchi uchun loyiha maqsadi va ishga tushirish yo'li noaniq. |
| R-04 | High | Phase 26 katalogi yo'q, lekin hujjat va root backend moduli bor. | Bosqichlar va kod joylashuvi bir xil standartda emas. |
| R-05 | High | GitHub Actions workflow faqat phase31, phase32 va phase33 testlarini ishga tushiradi; phase34 testlari hamda root backend, phase21–phase30 testlari kiritilmagan. | CI yashirin regressiyalarni o'tkazib yuborishi mumkin. |
| R-06 | High | Workflow path filterlari phase27–phase33 ni qamrab oladi, phase34 ni qamramaydi. | Faqat phase34 o'zgarishi CI ni ishga tushirmasligi mumkin. |
| R-07 | Medium | Phase 21 posting moduli `.models` va `.journal_controls` importlariga tayanadi; Phase 21 katalog daraxtida ushbu fayllar ko'rinmaydi. | Import/ishlash muammosi bo'lishi mumkin; amaliy import testi kerak. |
| R-08 | Medium | Phase 29 migratsiyasi va ORM modeli mavjud, lekin to'liq Alembic environment/config topilmadi. | Migratsiya zanjirini mustaqil qo'llash xavfsizligi tasdiqlanmagan. |
| R-09 | Medium | Phase 31 integration testlari schema yaratish/o'chirishni test DB ichida bajaradi. | Faqat maxsus disposable DB da ishlatilishi shart; productionga ulash mumkin emas. |

## 5. CI va test dalillari

GitHub Actions API orqali quyidagi run tekshirildi:

- Run: https://github.com/Alibozar/webnexa-/actions/runs/52874674624
- Head SHA: `508f4e27ac39e5f0428e141c60958c1af2b17523`
- Yakuniy holat: `completed`
- Conclusion: `success`
- Job: `postgres-outbox` — success.
- Ko'ringan muvaffaqiyatli qadamlar: PostgreSQL container initialization, checkout, Python setup, dependency installation, “Run PostgreSQL integration and static tests”, container cleanup.

Oldingi ikkita run muvaffaqiyatsiz tugagan:
- Run 52874371653 — setup-python pip cache dependency-file topolmagan.
- Run 52874542973 — dependency/test collection muammolari.

Phase 33 va Phase 34 hujjatlari ushbu xatolar sabablarini hamda tuzatishlarni qayd etadi. Oxirgi run muvaffaqiyatli. Biroq workflow buyrug'i `phase31/tests phase32/tests phase33/tests` ni ishga tushiradi; phase34 testlari unga qo'shilmagan. Shuning uchun Phase 34 testlari CI da bajarilgan deb hisoblanmaydi.

Ushbu audit davomida lokal testlar ishga tushirilmadi. CI run muvaffaqiyati GitHub Actions'dagi mavjud workflow bajarilganiga dalildir, barcha repository testlari yoki production readiness tasdig'i emas.

## 6. Xavfsizlik va operatsion holat

- GitHub tree inventarizatsiyasida `.env` yoki production secret fayli ko'rinmadi.
- Secretlar xavfsiz saqlanganini faqat tree ko'rinishidan to'liq isbotlab bo'lmaydi; tarix va workflow secret ishlatilishi keyingi security auditda tekshiriladi.
- Production database, server, DNS, domen yoki payment merchant hisoblariga ulanilmadi.
- Hech qanday migratsiya yoki deploy bajarilmadi.
- PostgreSQL test konfiguratsiyasidagi `webnexa_test` credentiallari faqat disposable test service uchun mo'ljallangan; productionda ishlatilmasligi kerak.

## 7. Keyingi bosqichga o'tish sharti

Keyingi bosqich — O'zbekiston bozorini va ko'rsatilgan raqobatchilarni manbalar bilan tahlil qilish, so'ng mavjud backend kodining WEBNEXA biznes talablari bilan mosligini xaritalash.

Kod ishlab chiqishdan oldin alohida texnik dizayn qarori talab qilinadi:
1. Mavjud Python/SQLAlchemy modullarini qaysi chegarada saqlash.
2. Web frontend va API ilovasining haqiqiy texnologik stekini tanlash.
3. CRM domain model va database migratsiyalarini yagona asosga keltirish.
4. CI ga barcha kerakli test guruhlarini qo'shish.
5. Mavjud posting/outbox qismini web-studio CRM moliyasiga bevosita bog'lashdan oldin domain mosligini tekshirish.

## 8. Yakuniy baho

**Audit bosqichi natijasi: dastlabki repository inventarizatsiyasi yakunlandi.**

**Platforma tayyorligi:** tasdiqlanmadi; hozircha web-studio platformasi emas.  
**CI:** oxirgi Phase 32 workflow run muvaffaqiyatli, lekin qamrovi cheklangan.  
**Production:** tekshirilmagan va o'zgartirilmagan.  
**Qolgan ish:** chuqur runtime/import audit, test qamrovini kengaytirish, arxitektura va biznes talablari bilan moslashtirish.



## 9. Chuqurroq modul tekshiruvi — qo'shimcha dalillar

Qo'shimcha ravishda Phase 21–25, Phase 27–28 va ularning testlari/manba fayllari ko'rib chiqildi.

- Phase 21 `operational_posting.py` `.models` va `.journal_controls` modullarini import qiladi. Repositoryda Phase 21 katalogi ichida `models.py`, `journal_controls.py` va `database.py` yo'q; `models_phase21_snippet.py` esa faqat model snippet ekanini o'z docstringida bildiradi. Phase 21 testi ham `app.database` va `app.models` import qiladi. Demak, bu bosqich to'liq mustaqil ishga tushadigan paket emas, host ilovaga qo'shilishi ko'zlangan integratsiya namunasi.
- Phase 21 Alembic migratsiyasi `0010_receivables_payables` revisioniga bog'langan, lekin shu repository daraxtida `0010` migratsiyasi va Alembic environment ko'rinmaydi. Migratsiya zanjiri bu repositoryning o'zida to'liq emas.
- Phase 22 README/hujjati authenticated API endpoint qo'shilganini aytadi, lekin Phase 22 katalogida endpoint routeri, Pydantic schema yoki route implementation fayli yo'q. Hujjatdagi endpointning haqiqiy runtime mavjudligi tasdiqlanmadi.
- Phase 23 `supplier_ledger_integration.py` nisbiy `.ledger_posting` importiga bog'langan, ammo ushbu katalogda `ledger_posting.py` topilmadi.
- Phase 24 `app.ledger_posting` moduliga bog'langan; repositoryda ushbu importni to'liq qondiradigan umumiy host application paketi aniqlanmadi.
- Phase 25 transportni tashqaridan inject qiladi; bu yaxshi ajratish, biroq haqiqiy HTTP client, auth token lifecycle, timeout, TLS, retry policy va production endpoint konfiguratsiyasi ushbu modulda yo'q.
- Phase 27–30 outbox worker/repository/runtime mantiqlarini bosqichma-bosqich qo'shadi. Phase 29 README static testlar PostgreSQL locking, isolation, worker crash yoki haqiqiy posting API ni tekshirmasligini ochiq qayd etadi.
- Phase 31 alohida PostgreSQL integration test kitini beradi; Phase 32 workflow uni CI da ishga tushirgan. Bu testlar outbox concurrency/lease/idempotency qismini tekshiradi, lekin WEBNEXA sayt/CRM funksiyalarini emas.

### Qo'shimcha baho

Mavjud kodni “tayyor backend” deb ta'riflash noto'g'ri bo'ladi. To'g'ri ta'rif: ayrim moliyaviy posting/outbox vazifalari uchun host ilovaga integratsiya qilinishi ko'zlangan Python modullari va alohida test harness. Ularni yangi WEBNEXA CRM domeniga ulashdan oldin import contract, model ownership, transaction boundary, migration lineage va API auth chegaralari birlashtirilishi kerak.
