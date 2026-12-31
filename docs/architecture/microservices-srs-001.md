# WEBNEXA — Mikroservislar arxitekturasi va SRS
**Hujjat:** ARCH-SRS-001  
**Versiya:** 1.0 (taklif)  
**Holat:** Loyihaviy hujjat; implementatsiya qilingan deb hisoblanmaydi.

## 1. Maqsad
WEBNEXA platformasini hozirgi modular monolith holatidan bosqichma-bosqich mustaqil deploy qilinadigan mikroservislarga o'tkazish uchun funksional chegaralar, ma'lumotlar egaligi, API va operatsion talablarni belgilash.

## 2. Arxitektura tamoyillari
- Har bir servis bitta aniq biznes mas'uliyatiga ega.
- Har bir servis o'z ma'lumotlarining yagona egasi (single writer) bo'ladi.
- Boshqa servis DB jadvaliga bevosita ulanmaydi.
- Sinxron chaqiruvlar REST/JSON; asinxron hodisalar RabbitMQ orqali.
- API versiyalanadi: `/api/v1`.
- Har bir so'rovda correlation/request ID uzatiladi.
- Xatolarga chidamlilik: timeout, bounded retry, circuit breaker va idempotency.
- Dastlab modular monolith saqlanadi; servislar faqat real ehtiyoj, test va migratsiya tayyor bo'lganda ajratiladi.

## 3. Servislar katalogi

| Servis | Mas'uliyat | O'z ma'lumotlari |
|---|---|---|
| Identity & Access | Login, token, rollar, ruxsatlar | users, roles, permissions, sessions |
| CRM | Lead, mijoz, aloqa tarixi | leads, clients, interactions |
| Project | Loyiha, milestone, task, assignment | projects, tasks, milestones |
| Finance | Taklif, invoice, payment, refund, ledger | quotes, invoices, payments, ledger |
| Document | Metadata, versiya, access policy | documents, versions, ACL metadata |
| Notification | Email/Telegram/SMS jo'natish holati | templates, messages, delivery_attempts |
| Delivery | Deploy topshiriqlari va release holati | deployment_jobs, releases |
| Reporting | Hisobot va agregatlar | read models, snapshots |

**Izoh:** Reporting boshqa servislarning DB larini o'qimaydi; eventlar yoki ruxsat etilgan API orqali o'z read modelini shakllantiradi.

## 4. API kontraktlari (dastlabki)

### Identity & Access
- POST /api/v1/auth/login
- POST /api/v1/auth/refresh
- POST /api/v1/auth/logout
- GET /api/v1/users/me
- GET /api/v1/permissions/me

### CRM
- POST /api/v1/leads
- GET /api/v1/leads
- POST /api/v1/clients
- GET /api/v1/clients/{client_id}
- PATCH /api/v1/clients/{client_id}

### Project
- POST /api/v1/projects
- GET /api/v1/projects/{project_id}
- POST /api/v1/projects/{project_id}/tasks
- PATCH /api/v1/tasks/{task_id}

### Finance
- POST /api/v1/quotes
- POST /api/v1/invoices
- POST /api/v1/payments
- GET /api/v1/invoices/{invoice_id}

### Document
- POST /api/v1/documents
- POST /api/v1/documents/{document_id}/versions
- GET /api/v1/documents/{document_id}
- GET /api/v1/documents/{document_id}/versions

### Notification
- POST /api/v1/notifications
- GET /api/v1/notifications/{message_id}

### Delivery
- POST /api/v1/deployments
- GET /api/v1/deployments/{deployment_id}
- POST /api/v1/releases

### Reporting
- GET /api/v1/reports/sales
- GET /api/v1/reports/projects
- GET /api/v1/reports/finance

API endpointlar dastlabki kontrakt nomlari; implementatsiyadan oldin request/response schema, status code, auth scope va pagination OpenAPI orqali qat'iylashtiriladi.

## 5. Hodisalar (RabbitMQ)
Tavsiya etiladigan event nomlari:
- crm.lead.created.v1
- crm.client.created.v1
- project.created.v1
- project.status_changed.v1
- finance.quote.accepted.v1
- finance.invoice.issued.v1
- finance.payment.received.v1
- document.version.uploaded.v1
- notification.delivery_failed.v1
- delivery.deployment.completed.v1

Har bir event envelope: event_id, event_type, occurred_at (UTC), producer, schema_version, correlation_id, payload. Consumer event_id bo'yicha deduplication qilishi kerak. Muhim DB yozuvlari uchun transactional outbox, consumer tomonida inbox/dedup jadvali ishlatiladi.

## 6. Ma'lumotlar va biznes qoidalari
- CRM mijoz identifikatorining egasi; Project va Finance mijozni o'z DB sida kerakli minimal snapshot yoki ID bilan bog'laydi.
- Project loyiha holati va tasklarning egasi.
- Finance quote/invoice/payment va moliyaviy audit izining egasi.
- Document fayl metadata va versiya egasi; real fayl obyekt saqlash tizimida bo'ladi.
- Fayl upload uchun presigned URL, checksum, MIME sniffing, hajm limiti, antivirus tekshiruvi va private bucket talab qilinadi.
- Pul summalari integer minor units yoki qat'iy decimal formatda; currency ISO 4217. Floating point ishlatilmaydi.
- Barcha muhim moliyaviy operatsiyalar audit logga yoziladi.

## 7. Xavfsizlik talablari
- TLS tashqi va servislararo trafikda.
- Access token qisqa muddatli; refresh token rotation va revoke.
- RBAC + resurs darajasida ownership/tenant tekshiruvi.
- Secretlar repoga yozilmaydi; secret manager yoki himoyalangan environment.
- Rate limit, login brute-force himoyasi, input validation.
- Fayllar private; URL vaqtinchalik va scope bilan cheklangan.
- PII minimal yig'iladi; retention va o'chirish siyosati belgilanadi.
- Audit logni oddiy foydalanuvchi o'zgartira olmaydi.

## 8. Infratuzilma (boshlang'ich)
- Docker image: servis boshiga alohida.
- API Gateway/reverse proxy: TLS termination, routing, request ID.
- PostgreSQL: dastlab bitta cluster bo'lishi mumkin, ammo servis boshiga alohida database/schema va alohida credential; keyinchalik zaruratga qarab alohida instance.
- Redis: cache va qisqa muddatli rate-limit; asosiy biznes ma'lumotlari uchun emas.
- RabbitMQ: durable queue, dead-letter queue, retry policy.
- Object storage: private bucket, lifecycle policy.
- Observability: structured logs, metrics, traces; Prometheus/Grafana va OpenTelemetry.
- Backup: avtomatik, shifrlangan, restore sinovi bilan.

## 9. Ishonchlilik va operatsion talablar
- Liveness va readiness health endpointlar.
- Har bir servis uchun resource limit va graceful shutdown.
- DB migration servisga tegishli va backward-compatible.
- Retry faqat idempotent operatsiyalarda; cheksiz retry taqiqlanadi.
- DLQ xabarlari monitoring qilinadi va qo'lda qayta ishlash tartibi bo'ladi.
- RPO/RTO qiymatlari biznes talabi va server byudjeti asosida alohida tasdiqlanadi.

## 10. Test va qabul mezonlari
1. Unit testlar biznes qoidalarni qamrab oladi.
2. API contract testlar servislar o'rtasidagi moslikni tekshiradi.
3. Integration testlar DB va broker bilan ishlashni tekshiradi.
4. E2E testlar lead → client → project → quote → invoice → payment oqimini tekshiradi.
5. Security testlar IDOR, RBAC, rate limit, token va file access holatlarini qamraydi.
6. Migration testlar mavjud ma'lumot yo'qolmasligini isbotlaydi.
7. Load testlar kutilayotgan yuk va latency SLO bilan solishtiriladi.
8. Deploy rollback va backup restore amalda sinovdan o'tadi.

## 11. Bosqichma-bosqich migratsiya
1. Hozirgi modular monolith uchun regression test va OpenAPI baseline yaratish.
2. Modullar orasidagi bevosita import/DB bog'liqliklarini xaritalash.
3. Event/outbox va observability asosini joriy etish.
4. Eng kam bog'langan Notification modulini ajratish (pilot).
5. Document modulini private object storage bilan ajratish.
6. CRM va Project chegaralarini ajratish.
7. Finance servisni eng oxirida, audit va reconciliation bilan ajratish.
8. Gateway routing, contract test, rollback va production monitoringni yakunlash.

Har bir bosqich uchun alohida branch/PR, backup, migratsiya rejasi va rollback rejasi talab qilinadi. Bir martada barcha servislarni ajratish tavsiya etilmaydi.

## 12. Ochiq qarorlar
- Tenant modeli: bitta WEBNEXA tashkiloti yoki keyinchalik multi-tenant.
- Authentication: mavjud authni kengaytirish yoki OIDC provider.
- Message broker: RabbitMQ (hozirgi taklif).
- Fayl storage provider va region.
- Har bir servis uchun alohida DB yoki bitta cluster ichida alohida database.
- RPO/RTO, retention va monitoring SLO.
- Production deployment topologiyasi va server resurslari.

## 13. Hozirgi holat va cheklov
Ushbu hujjat arxitektura taklifi. U mavjud kodni mikroservisga aylantirmaydi, deploy qilmaydi va production readinessni tasdiqlamaydi. Amaldagi kod, dependency, test va server muhitiga mosligi keyingi texnik auditda tekshiriladi.
