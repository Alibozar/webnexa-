# WEBNEXA Enterprise Website — frontend foundation

A responsive, multilingual (Uzbek/Russian/English) corporate website starter built with Next.js 14, React, TypeScript and Tailwind CSS.

## Run locally

```bash
npm install
npm run dev
```

Open http://localhost:3000.

## Production build

```bash
npm run build
npm start
```

## Current scope
- Responsive corporate landing page
- Language switcher (UZ / RU / EN)
- Services, approach, process, about and contact sections
- SEO metadata and Open Graph defaults
- Accessible labels for primary controls

## Not yet production-connected
- Contact form currently demonstrates front-end interaction only; it does not send or persist submissions.
- CRM/API integration is not configured.
- Portfolio entries, legal company details, contact channels, social profiles and verified case studies must be supplied before launch.
- Domain, hosting, DNS and deployment have intentionally not been changed.

## Recommended next engineering steps
1. Confirm brand copy, official contact details and legal footer information.
2. Implement API-backed lead intake with validation, spam protection and CRM integration.
3. Add CMS/admin workflow for services, portfolio, blog and translations.
4. Add analytics with consent controls, sitemap, robots and structured data.
5. Run accessibility, security, performance and cross-browser QA.
6. Configure Cloudflare and deploy only after explicit approval.

## Backend API
See `backend/README.md`. The contact form now submits to `POST /api/v1/leads`.
Run PostgreSQL with `docker compose up -d db`, then start the FastAPI service from `backend/`.
Set `NEXT_PUBLIC_API_BASE_URL` in the frontend environment. CRM sync and production deployment are not included yet.

## Admin foundation
- Admin UI: `/admin`
- Admin API: `/api/v1/admin/*`
- Configure `ADMIN_EMAIL`, `ADMIN_PASSWORD` and `ADMIN_TOKEN_SECRET` in `backend/.env` before attempting login. The example defaults intentionally refuse login.
- See `docs/ADMIN-CMS-STATUS.md` for limitations and production hardening requirements.


## Phase 10 — Documents and reporting
Authenticated exports are available from the finance console:
- quote PDF: `/api/v1/admin/finance/quotes/{id}/pdf`
- contract information-sheet PDF: `/api/v1/admin/finance/contracts/{id}/pdf`
- finance CSV: `/api/v1/admin/finance/reports/export.csv`

See `docs/PHASE-10-DOCUMENTS-AND-REPORTS.md` for validation and legal/accounting limitations.


## Phase 11 — Operations and automation
The operations workspace is available at `/admin/operations`. It monitors leads, projects, task deadlines, sales pipeline and the local notification outbox. CRM tasks can be assigned to active staff members. Leads can be converted to clients through the authenticated API. Email and Telegram messages are queued only; actual delivery is intentionally disabled pending provider setup and approval.
See `docs/PHASE-11-OPERATIONS-AUTOMATION.md`.


## Phase 12 — Analytics & KPI
See `docs/PHASE-12-ANALYTICS-KPI-BI.md`. The authenticated management analytics dashboard is available at `/admin/analytics`.


## Phase 13 — Accounting, Tax & Payroll
See `docs/PHASE-13-ACCOUNTING-TAX-PAYROLL.md`. Internal accounting cash-flow, configurable tax parameters and controlled payroll register are available at `/admin/accounting`.
