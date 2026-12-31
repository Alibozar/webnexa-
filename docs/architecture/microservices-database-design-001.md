# WEBNEXA — Mikroservislar ma'lumotlar bazasi dizayni
**Hujjat:** DATA-ARCH-001  
**Versiya:** 1.0 (taklif)  
**Branch:** fix/audit-remediation-2026-12  
**Holat:** Dizayn hujjati; DB migratsiyasi yoki servis ajratilishi bajarilganini anglatmaydi.

## 1. Maqsad va doira
Ushbu hujjat Identity, CRM, Project, Finance, Document, Notification, Delivery va Reporting servislarining ma'lumotlar egaligi, asosiy jadvallari, kalitlari va servislararo bog'lanish usulini belgilaydi.

## 2. Amaldagi koddan kuzatilgan holat
Branchdagi mavjud SQLAlchemy modellarida:
- `users` jadvali user ID, login, email, role va optional `client_id` saqlaydi.
- `clients` jadvali mijozning nomi, kompaniya, email, telefon va notes maydonlariga ega.
- `leads` jadvali lead ma'lumotlarini, assigned user va optional client ID ni saqlaydi.
- `projects` va `project_tasks` loyihalar va vazifalarni saqlaydi; ular hozircha users/clients/leads jadvallariga SQL ForeignKey bilan bog'langan.
- `project_documents`, `document_versions`, `document_audit_events` hujjat metadata, versiya va audit ma'lumotlarini saqlaydi. Version storage_status default `awaiting_storage`; bu modelning o'zi real object storage mavjudligini isbotlamaydi.
- `quotes`, `quote_items`, `invoices`, `payments` billing.py ichida. Ular clients, projects, users va bir-biriga ForeignKey bilan bog'langan.
- Finance modelida Numeric(18,2) summalar, Numeric(12,3) miqdorlar va currency string ishlatilgan.

**Muhim migratsiya oqibati:** amaldagi jadvallar orasida servislararo SQL ForeignKey bog'lanishlari bor. Mikroservisga o'tishda bunday bog'lanishlar servislararo DB FK sifatida saqlanmaydi. ID qiymatlari va kerakli minimal snapshotlar servislar ichida saqlanadi, muvofiqlik API/event orqali tekshiriladi. Bu o'zgarishlar migratsiya va regression test talab qiladi.

## 3. Maqsadli database topologiyasi
Boshlang'ich arzon infratuzilma uchun bitta PostgreSQL cluster ichida servis boshiga alohida database va alohida credential ishlatish mumkin. Bu faqat tarmoq/credential darajasidagi izolyatsiyani beradi; keyinchalik yuqori yuk yoki mustaqil SLA talab qilinsa instance ajratiladi.

| Database | Owner service | Izoh |
|---|---|---|
| identity_db | Identity & Access | Foydalanuvchi va auth |
| crm_db | CRM | Lead va client |
| project_db | Project | Project va task |
| finance_db | Finance | Quote, invoice, payment |
| document_db | Document | Metadata va versiyalar |
| notification_db | Notification | Xabar va delivery status |
| delivery_db | Delivery | Deploy va release |
| reporting_db | Reporting | Read model va agregatlar |

Hech bir servis boshqa database uchun write credential olmaydi.

## 4. Identity & Access — identity_db

### users
- id UUID PK
- username VARCHAR(80) UNIQUE NOT NULL
- email VARCHAR(254) UNIQUE NOT NULL
- full_name VARCHAR(160) NOT NULL
- password_hash VARCHAR(255) NOT NULL
- is_active BOOLEAN NOT NULL
- created_at TIMESTAMPTZ NOT NULL

### roles
- id UUID PK
- code VARCHAR(64) UNIQUE NOT NULL
- name VARCHAR(120) NOT NULL

### permissions
- id UUID PK
- code VARCHAR(120) UNIQUE NOT NULL
- description TEXT

### user_roles
- user_id UUID FK -> users.id
- role_id UUID FK -> roles.id
- PRIMARY KEY (user_id, role_id)

### role_permissions
- role_id UUID FK -> roles.id
- permission_id UUID FK -> permissions.id
- PRIMARY KEY (role_id, permission_id)

### refresh_sessions
- id UUID PK
- user_id UUID FK -> users.id
- token_hash VARCHAR(255) UNIQUE NOT NULL
- expires_at TIMESTAMPTZ NOT NULL
- revoked_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ NOT NULL

Identity service ichidagi FKlar saqlanadi. CRM client bog'lanishi Identity DB ichida cross-service FK bo'lmaydi; user token/claim va CRM API orqali tekshiriladi.

## 5. CRM — crm_db

### leads
- id UUID PK
- name VARCHAR(120) NOT NULL
- contact VARCHAR(180) NOT NULL
- service VARCHAR(100) NULL
- brief TEXT NULL
- preferred_locale VARCHAR(2) NOT NULL
- source VARCHAR(40) NOT NULL
- status VARCHAR(24) NOT NULL
- assigned_user_id UUID NULL (identity user ID; cross-service FK emas)
- converted_client_id UUID NULL (clients.id ga ichki FK bo'lishi mumkin)
- consent_at TIMESTAMPTZ NOT NULL
- created_at TIMESTAMPTZ NOT NULL

### clients
- id UUID PK
- name VARCHAR(160) NOT NULL
- company VARCHAR(180) NULL
- email VARCHAR(254) NULL
- phone VARCHAR(40) NULL
- notes TEXT NULL
- lifecycle_status VARCHAR(24) NOT NULL
- created_at TIMESTAMPTZ NOT NULL

### client_contacts
- id UUID PK
- client_id UUID FK -> clients.id
- name VARCHAR(160) NOT NULL
- email VARCHAR(254) NULL
- phone VARCHAR(40) NULL
- is_primary BOOLEAN NOT NULL

CRM lead->client conversion bir transaction ichida CRM DB da bajariladi. Project va Finance ga `crm.client.created.v1` yoki `crm.client.updated.v1` eventlari yuboriladi.

## 6. Project — project_db

### projects
- id UUID PK
- client_id UUID NOT NULL (CRM client ID; cross-service FK emas)
- lead_id UUID NULL (CRM lead ID; cross-service FK emas)
- name VARCHAR(180) NOT NULL
- description TEXT NULL
- status VARCHAR(24) NOT NULL
- owner_user_id UUID NOT NULL (Identity user ID; cross-service FK emas)
- start_date DATE NULL
- due_date DATE NULL
- created_at TIMESTAMPTZ NOT NULL

### project_tasks
- id UUID PK
- project_id UUID FK -> projects.id
- title VARCHAR(180) NOT NULL
- description TEXT NULL
- status VARCHAR(24) NOT NULL
- assignee_user_id UUID NULL (Identity user ID; cross-service FK emas)
- due_date DATE NULL
- created_at TIMESTAMPTZ NOT NULL

### project_members
- project_id UUID FK -> projects.id
- user_id UUID (Identity user ID)
- membership_role VARCHAR(40)
- PRIMARY KEY (project_id, user_id)

Project servis CRM dan client ID mavjudligini API orqali tekshiradi va kerakli client display snapshotini saqlashi mumkin. Snapshot authoritative CRM record o'rnini bosmaydi.

## 7. Finance — finance_db

### quotes
- id UUID PK
- client_id UUID NOT NULL (CRM ID; cross-service FK emas)
- project_id UUID NULL (Project ID; cross-service FK emas)
- number VARCHAR(40) UNIQUE NOT NULL
- status VARCHAR(20) NOT NULL
- currency CHAR(3) NOT NULL
- subtotal NUMERIC(18,2) NOT NULL
- tax_amount NUMERIC(18,2) NOT NULL
- total NUMERIC(18,2) NOT NULL
- valid_until DATE NULL
- created_by_user_id UUID NOT NULL (Identity ID)
- created_at TIMESTAMPTZ NOT NULL

### quote_items
- id UUID PK
- quote_id UUID FK -> quotes.id
- description VARCHAR(240) NOT NULL
- quantity NUMERIC(12,3) NOT NULL
- unit_price NUMERIC(18,2) NOT NULL
- line_total NUMERIC(18,2) NOT NULL

### invoices
- id UUID PK
- client_id UUID NOT NULL (CRM ID; cross-service FK emas)
- project_id UUID NULL (Project ID; cross-service FK emas)
- quote_id UUID NULL (Finance ichidagi quotes.id FK)
- number VARCHAR(40) UNIQUE NOT NULL
- status VARCHAR(20) NOT NULL
- currency CHAR(3) NOT NULL
- subtotal, tax_amount, total NUMERIC(18,2) NOT NULL
- issued_on DATE NULL
- due_on DATE NULL
- created_by_user_id UUID NOT NULL (Identity ID)
- created_at TIMESTAMPTZ NOT NULL

### payments
- id UUID PK
- invoice_id UUID FK -> invoices.id
- amount NUMERIC(18,2) NOT NULL
- currency CHAR(3) NOT NULL
- method VARCHAR(24) NOT NULL
- reference VARCHAR(120) NULL
- status VARCHAR(20) NOT NULL
- received_on DATE NOT NULL
- recorded_by_user_id UUID NOT NULL (Identity ID)
- idempotency_key VARCHAR(128) UNIQUE NULL
- created_at TIMESTAMPTZ NOT NULL

Moliyaviy summa uchun floating point ishlatilmaydi. Currency va rounding siyosati qat'iy bo'lishi shart. Invoice/payment o'zgarishlari audit qilinadi; payment yozuvi idempotent bo'ladi.

## 8. Document — document_db

### documents
- id UUID PK
- project_id UUID NOT NULL (Project ID; cross-service FK emas)
- title VARCHAR(180) NOT NULL
- category VARCHAR(40) NOT NULL
- created_by_user_id UUID NOT NULL (Identity ID)
- created_at TIMESTAMPTZ NOT NULL

### document_versions
- id UUID PK
- document_id UUID FK -> documents.id
- version_number INTEGER NOT NULL
- original_filename VARCHAR(255) NOT NULL
- declared_mime_type VARCHAR(120) NOT NULL
- detected_mime_type VARCHAR(120) NULL
- declared_size_bytes BIGINT NOT NULL
- sha256 CHAR(64) NOT NULL
- object_key TEXT NULL
- storage_status VARCHAR(24) NOT NULL
- malware_scan_status VARCHAR(24) NOT NULL
- created_by_user_id UUID NOT NULL (Identity ID)
- created_at TIMESTAMPTZ NOT NULL
- UNIQUE(document_id, version_number)

Object storage private bucketda bo'ladi. DB ga binary fayl yozilmaydi. Upload lifecycle: pending -> uploaded -> scanned -> available yoki rejected. Faylni yuklash yakunlanmaguncha available qilib ko'rsatish mumkin emas.

### document_audit_events
- id UUID PK
- document_id UUID FK -> documents.id
- version_id UUID NULL (document_versions.id)
- actor_user_id UUID NOT NULL
- action VARCHAR(40) NOT NULL
- detail JSONB NULL
- created_at TIMESTAMPTZ NOT NULL

## 9. Notification — notification_db

### notification_templates
- id UUID PK
- code VARCHAR(100) UNIQUE NOT NULL
- channel VARCHAR(20) NOT NULL
- locale VARCHAR(5) NOT NULL
- subject TEXT NULL
- body TEXT NOT NULL
- is_active BOOLEAN NOT NULL

### notification_messages
- id UUID PK
- recipient_ref VARCHAR(254) NOT NULL
- channel VARCHAR(20) NOT NULL
- template_code VARCHAR(100) NULL
- payload JSONB NOT NULL
- status VARCHAR(24) NOT NULL
- correlation_id UUID NULL
- created_at TIMESTAMPTZ NOT NULL

### delivery_attempts
- id UUID PK
- message_id UUID FK -> notification_messages.id
- attempt_number INTEGER NOT NULL
- provider_response TEXT NULL
- attempted_at TIMESTAMPTZ NOT NULL

## 10. Delivery — delivery_db

### deployment_jobs
- id UUID PK
- project_id UUID NOT NULL (Project ID; cross-service FK emas)
- target_environment VARCHAR(24) NOT NULL
- requested_by_user_id UUID NOT NULL (Identity ID)
- status VARCHAR(24) NOT NULL
- idempotency_key VARCHAR(128) UNIQUE NOT NULL
- started_at TIMESTAMPTZ NULL
- finished_at TIMESTAMPTZ NULL
- failure_code VARCHAR(80) NULL
- created_at TIMESTAMPTZ NOT NULL

### releases
- id UUID PK
- project_id UUID NOT NULL
- version VARCHAR(80) NOT NULL
- artifact_digest VARCHAR(128) NOT NULL
- status VARCHAR(24) NOT NULL
- created_at TIMESTAMPTZ NOT NULL

Delivery servisi faqat aniq ruxsat etilgan environment va projectlar uchun deploy qiladi. Secret va production credentiallar DB yoki Git repo ichida saqlanmaydi.

## 11. Reporting — reporting_db
Reporting DB faqat read model va agregatlarni saqlaydi:
- daily_sales (date, currency, invoice_count, paid_total)
- project_status_snapshot (project_id, status, owner_user_id, snapshot_at)
- lead_funnel_snapshot (date, status, count)
- service_delivery_metrics (date, deployment_status, count)

Bu jadvallar authoritative source emas. Ular eventlar asosida qayta qurilishi mumkin.

## 12. Asosiy indeks va constraintlar
- Har bir jadvalda UUID PK.
- ForeignKey faqat o'z servisining DB ichidagi jadvallariga.
- Email/username/number kabi unique biznes kalitlar.
- Ko'p so'raladigan status + created_at, owner_user_id, client_id, project_id maydonlariga indekslar.
- Pagination uchun (created_at, id) composite indekslari.
- Event consumerda event_id UNIQUE.
- Pul maydonlarida CHECK(amount >= 0) va kerakli biznes constraintlar.
- Statuslar uchun enum yoki CHECK constraint; ruxsat etilgan transitionlar service layerda ham tekshiriladi.

## 13. ER diagramma (servis ichidagi bog'lanishlar)

```mermaid
erDiagram
  USERS ||--o{ USER_ROLES : has
  ROLES ||--o{ USER_ROLES : assigned
  ROLES ||--o{ ROLE_PERMISSIONS : grants
  PERMISSIONS ||--o{ ROLE_PERMISSIONS : included

  CLIENTS ||--o{ LEADS : converts_from
  PROJECTS ||--o{ PROJECT_TASKS : contains
  PROJECTS ||--o{ DOCUMENTS : has
  DOCUMENTS ||--o{ DOCUMENT_VERSIONS : versions
  DOCUMENTS ||--o{ DOCUMENT_AUDIT_EVENTS : audited

  QUOTES ||--o{ QUOTE_ITEMS : contains
  QUOTES ||--o| INVOICES : converted_to
  INVOICES ||--o{ PAYMENTS : paid_by
  NOTIFICATION_MESSAGES ||--o{ DELIVERY_ATTEMPTS : attempts
```

Diagrammadagi bloklar servislar kesimida ajratilgan. CRM-client, Project-client, Finance-client va Identity-user ID lar o'rtasida servislararo DB FK yo'q.

## 14. Event/outbox/inbox jadvallari
Har bir write-service uchun:
- outbox_events(event_id UUID PK, aggregate_type, aggregate_id, event_type, payload JSONB, occurred_at, published_at NULL, attempts)
- inbox_events(event_id UUID PK, consumer_name, processed_at, status)

Biznes yozuvi va outbox event bitta DB transaction ichida commit qilinadi. Publisher eventni brokerga yuboradi; consumer event_id bo'yicha takroriy qayta ishlashni bloklaydi. DLQ va retry siyosati alohida konfiguratsiya qilinadi.

## 15. Migratsiya rejasi
1. Mavjud DB schema va Alembic migrationlarini to'liq inventarizatsiya qilish.
2. Joriy FK, indeks, unique va nullable constraintlar ro'yxatini chiqarish.
3. Regression va data-integrity testlarini yaratish.
4. Har bir servis uchun DB/schema va credential yaratish.
5. CRM/Identity/Project ID mapping va snapshot strategiyasini tasdiqlash.
6. Outbox/inbox jadvallari va event consumerlarni joriy etish.
7. Backfill, dual-read/dual-write faqat aniq consistency rejasi bilan; nazoratsiz dual-write taqiqlanadi.
8. Cutoverdan oldin backup va restore sinovi.
9. Read-only verification va reconciliation.
10. Rollback oynasi va eski jadvallarni saqlash muddati belgilanadi.

## 16. Qabul mezonlari
- Har bir jadvalning yagona owner servisi ko'rsatilgan.
- Servislararo FK yo'q.
- DB credentiallar least-privilege.
- Mavjud ma'lumotlar soni va checksum/reconciliation bilan tekshiriladi.
- Migrations up/down yoki rollback strategiyasi testdan o'tadi.
- Contract, integration, security va E2E testlar muvaffaqiyatli.
- Backup restore amalda sinovdan o'tgan.
- Finance totals va payment reconciliation mos keladi.

## 17. Ochiq qarorlar
- Multi-tenant talab qilinadimi; tenant_id barcha domain jadvallariga qo'shiladimi?
- Audit log retention va shaxsiy ma'lumotlarni o'chirish siyosati.
- UUID v4 yoki UUID v7.
- Pulni minor-unit integerga o'tkazish yoki Numeric(18,2) saqlash.
- Alohida DB yoki alohida PostgreSQL instance qachon kerak bo'ladi?
- Fayl storage provider, region, malware scanning va lifecycle.
- RPO/RTO va backup retention.

## 18. Cheklov
Ushbu hujjat branchdagi ko'rib chiqilgan SQLAlchemy modellariga tayangan holda tuzilgan target design. U hali migration, yangi database, broker yoki mikroservis deploy qilmaydi. To'liq schema inventarizatsiyasi, migratsiya fayllari, testlar va real DB bilan moslik alohida tekshirilishi shart.
