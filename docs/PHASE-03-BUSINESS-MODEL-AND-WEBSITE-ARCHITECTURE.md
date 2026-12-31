# PHASE 03 — WEBNEXA BUSINESS MODEL & WEBSITE ARCHITECTURE

**Status:** Draft baseline — ready for product/design review  
**Date:** 2026-12-31  
**Repository:** Alibozar/webnexa- · branch: main  
**Scope:** Business model, offer structure, customer journey, website sitemap, CRM requirements and delivery workflow. Documentation only; no website or CRM implementation in this phase.

## 1. Executive decisions

WEBNEXA is positioned as a full-service digital studio for Uzbekistan-based small and medium businesses, growing companies and organisations that need a measurable web presence or internal web software.

Core promise: **clear scope, transparent pricing, accountable delivery and ongoing support**. Avoid unsupported claims such as “No. 1”, guaranteed sales, fabricated client logos, invented case studies or unverified performance statistics.

Primary acquisition channels:
- Website enquiries and quote calculator
- Telegram
- Phone / callback
- Email
- Referral / partner
- Direct outreach and consultation

Languages: Uzbek (Latin), Russian and English. Uzbek is the default language. Use locale-prefixed routes (/uz/, /ru/, /en/) or a documented equivalent; every translated page must have canonical and hreflang relationships. Do not mix languages within a page.

## 2. Target customers and problems

| Segment | Typical need | Suitable offer |
|---|---|---|
| Micro and small business | Establish online presence, receive enquiries | Landing / business card |
| Local service company | Explain services, build trust, collect leads | Corporate website |
| Retailer / distributor | Publish product range and enquiries | Product catalogue |
| Retail / multi-category seller | Cart, checkout, order operations | E-commerce |
| Growing company | Reduce manual work, connect systems | CRM / web application |
| Established organisation | Integrations, role controls, reporting | Custom development |

Initial verticals to support in messaging: retail, education, professional services, construction/real estate, hospitality and manufacturing. These are target segments, not claimed clients.

## 3. Value proposition and differentiation

1. Written scope before work begins: pages, functions, integrations, content responsibilities and exclusions.
2. Transparent package boundaries and change-request pricing.
3. Trilingual-ready architecture, with actual translation quality reviewed before publication.
4. Mobile-first interface and accessibility-conscious components.
5. Analytics and lead tracking configured only with customer consent and valid account access.
6. Source-code and handover documentation defined in the contract.
7. Support options and response windows stated explicitly.
8. No fake portfolio: use clearly labelled demo concepts until genuine client work is approved for publication.

## 4. Service catalogue

### 4.1 Website products

| Service | Proposed starting range (UZS) | Indicative delivery | Base scope |
|---|---:|---:|---|
| Landing page | 3.5–5.5 mln | 7–15 working days | One long-form page, responsive layout, enquiry form |
| Business-card site | 3–5 mln | 7–12 working days | Up to 5 pages, contact details, map link, basic SEO |
| Corporate website | 7–12 mln | 15–30 working days | Up to 10 standard pages, CMS/admin as scoped |
| Product catalogue | 8–14 mln | 15–30 working days | Catalogue, categories, product detail, enquiry |
| Online store | 12–22 mln | 25–50 working days | Product catalogue, cart, order flow; payment integration separately scoped |
| CRM / web application | 25 mln+ | 30–90+ working days | Discovery-led specification, roles, workflows, reporting |

These are WEBNEXA planning ranges, not a verified market median, binding quote, tax-inclusive statement or guaranteed final price. Each quote must be recalculated against complexity, content, design, integrations, hosting, licensing, taxes and delivery capacity.

### 4.2 Add-on services

- Copywriting and content entry
- Translation and proofreading (UZ/RU/EN)
- Brand identity and UI/UX design
- SEO setup and ongoing SEO
- Analytics / Search Console / Yandex Metrica setup
- Telegram bot or Telegram Web App
- CRM integrations and automation
- Product data import
- Maintenance, backups and security updates
- Hosting / domain assistance (customer-owned accounts and explicit approval required)

Indicative monthly planning ranges: maintenance 0.7–1.5 mln UZS/month; SEO 2.5–5 mln UZS/month. These are proposals pending a cost and capacity model, not final public tariffs.

### 4.3 Package definition rules

Every commercial proposal must state:
- Number of unique page templates and included pages
- Number of languages and who supplies translations
- Number of products / records for initial data entry
- Forms, user roles and integrations included
- Design revision rounds (recommend 2 consolidated rounds)
- Customer-provided assets and content dependencies
- Hosting, domain, paid plugins, SMS and payment-provider fees excluded unless explicitly listed
- Warranty period, maintenance plan and response hours
- Delivery milestones, acceptance criteria and payment schedule
- Out-of-scope change-request hourly or fixed price

Do not advertise “unlimited revisions”, “lifetime support” or fixed delivery dates before requirements and dependencies are agreed.

## 5. Revenue model

Primary revenue:
1. Fixed-price project delivery, milestone billed.
2. Monthly maintenance and support subscriptions.
3. SEO / content / optimisation retainers.
4. Separately priced integrations and change requests.
5. Discovery / technical audit where scope is uncertain.

Recommended project payment model for proposal testing: 40% start, 40% after approved staging milestone, 20% after acceptance and handover. This is a commercial proposal, not a legal requirement; adjust per project and document in the signed agreement. Do not start paid third-party services or incur customer expenses without approval.

## 6. Sales funnel and customer journey

1. Visitor enters via a service page, portfolio, referral or campaign.
2. Visitor selects service and submits a quote/consultation form.
3. CRM creates a lead with source, campaign, language, consent and timestamp.
4. Team checks completeness and responds within the published business-hours target.
5. Discovery call / brief clarifies goals, audience, pages, integrations, content and budget.
6. CRM creates a qualified opportunity and proposal version.
7. Customer approves scope, price, schedule and contract.
8. Invoice/payment milestones are recorded; project is created from the accepted proposal.
9. Kick-off, design, build, review, QA and customer acceptance.
10. Handover, warranty and optional maintenance subscription.
11. Follow-up for feedback, referrals and future improvements; request public testimonial only with permission.

Suggested internal lead stages: new → contacted → qualified → discovery → proposal_sent → negotiation → won/lost. Lost reason is mandatory for reporting. Never mark a lead “won” merely because a proposal was sent.

## 7. Website sitemap

### Public pages (all three locales)

- Home
- About WEBNEXA
- Services overview
- Landing page development
- Business-card website development
- Corporate website development
- Product catalogue development
- E-commerce development
- CRM and custom web applications
- UI/UX and branding
- SEO and analytics
- Website support and maintenance
- Pricing / packages
- Price calculator
- Portfolio / case studies
- Case-study detail
- Process / how we work
- Blog / insights
- Blog article
- FAQ
- Contact
- Request a quote / consultation
- Privacy policy
- Terms of service
- Cookie notice / preferences where applicable

### Functional page requirements

**Home:** clear value proposition, core services, process, package preview, genuine portfolio/demo label, FAQ and primary CTA.

**Service detail:** problem, deliverables, process, inclusions/exclusions, timeline range, price-from only when defensible, FAQs and enquiry CTA.

**Pricing:** comparable packages, explicit limits, add-ons, recurring costs, quote disclaimer and calculator.

**Calculator:** service type, approximate page count, languages, catalogue/product volume, integrations, content assistance, urgency and support. Output is an estimate, not a binding offer; store calculator inputs with the lead and clearly explain exclusions.

**Portfolio:** only verified projects with permission. Demo concepts carry a visible “Demo concept — not a client project” label.

**Contact / quote:** name, company (optional), phone or Telegram, email (optional), service, budget range (optional), brief, preferred language, contact preference, privacy notice and consent record. Minimise personal data and do not request passwords or payment-card details.

**Legal pages:** publish only after Uzbekistan-specific legal review; this document is not legal advice and does not constitute approved legal text.

## 8. CRM / admin functional architecture

### Modules
1. Dashboard and operational KPIs
2. Leads and source attribution
3. Clients and contact persons
4. Opportunities / sales pipeline
5. Proposals and proposal versions
6. Contracts and acceptance records
7. Invoices and payment records
8. Expenses and supplier records
9. Projects, milestones and deliverables
10. Tasks, comments and activity history
11. Team members, roles and permissions
12. Services, packages and price configuration
13. Notifications and communication log
14. Financial reports and exports
15. Audit log and system settings

### Core entities (logical model)
- users, roles, permissions, user_role_assignments
- leads, lead_sources, lead_events, consent_records
- clients, client_contacts
- opportunities, opportunity_stage_history
- services, packages, package_features, price_rules
- proposals, proposal_items, proposal_versions
- contracts, contract_events
- invoices, invoice_items, payments, refunds
- expenses, expense_categories, suppliers
- projects, project_members, milestones, deliverables
- tasks, task_comments, attachments
- notifications, communication_events, audit_logs

Financial records must distinguish issued invoice, received payment, refund, expense and recognised revenue. Do not treat an invoice as cash received. Preserve immutable event/audit history for critical financial actions; corrections should be recorded as reversals/adjustments rather than silently overwriting posted records.

### Roles and access (initial RBAC proposal)
- Owner / Super Admin: all configuration and oversight.
- Sales: leads, clients, opportunities, proposals; no unrestricted financial configuration.
- Project Manager: assigned projects, milestones, tasks, client updates.
- Developer / Designer: assigned project tasks and approved project assets.
- Finance: invoices, payments, expenses and financial reports.
- Content / SEO: assigned content and SEO tasks.
- Read-only auditor: approved read-only reporting and audit logs.

Apply least privilege, MFA for privileged users, session controls, server-side authorisation and audit events. Team login is required; shared accounts are prohibited.

## 9. Lead capture and integration rules

All channels should create or update one CRM lead record where possible:
- Website forms: server-side validation, spam controls, consent timestamp and source URL.
- Telegram: bot/webhook identity mapped to channel; do not expose bot token.
- Phone: manual entry with source and call outcome.
- Email: manual or approved mailbox integration; preserve message reference and consent.
- Referral: source and referrer recorded where appropriate.

Integrations are staged:
1. Email notifications and Telegram notifications.
2. Analytics / Search Console / Yandex Metrica.
3. Payme / Click payment acceptance only after merchant onboarding, official provider documentation, test credentials and explicit approval.
4. Accounting/bank export or API only after provider access and reconciliation requirements are confirmed.

No API key, merchant secret, bot token or personal data may be committed to Git. Use environment variables and secret management. Payment integration must never store raw card details.

## 10. Operational delivery workflow

Lead → Discovery → Proposal → Contract → Deposit → Kick-off → UX/UI → Build → QA → Customer UAT → Final payment → Handover → Warranty / Support

Gate criteria:
- Discovery complete before fixed quote.
- Signed scope and payment condition before production work.
- Design approval before full build.
- Content and integration access supplied by customer before relevant implementation.
- QA and security checks passed before release.
- Customer acceptance and handover checklist completed before closure.

A staging environment is used for customer review. Production deployment, DNS, domain purchase, hosting purchase, live payment activation and production data changes require separate explicit authorisation.

## 11. Initial performance indicators (internal targets, not public claims)

Track from actual CRM data:
- Leads by source and service
- First-response time
- Lead-to-discovery and proposal-to-win conversion
- Average project value
- Gross margin by project
- On-time milestone rate
- Rework / change-request ratio
- Support renewal rate
- Customer satisfaction after delivery

Do not publish numerical targets or achievements until baseline data exists and measurement definitions are approved.

## 12. Uzbekistan business setup — due diligence note

Official government guidance describes registration options including self-employed status, individual entrepreneurship and legal entities such as an LLC, and directs applicants to the Birdarcha / public-services process. Eligibility depends on the exact activity and current rules. Before WEBNEXA begins commercial operations, verify the permitted activity list, tax regime, invoicing, employment and contractual obligations with current official sources and a qualified local accountant/lawyer. A self-employed status must not be assumed suitable for an agency model with hired staff or activities outside the current permitted list.

Official references consulted:
- MyGov — For Entrepreneurs: https://my.gov.uz/en/life-situations/9c03ead1-b474-4e69-8e94-1261d3d7524a
- Government portal — State registration of business entities: https://gov.uz/en/pages/Tadbirkorlik_subyektlarini_davlat_royxatidan_otkazish
- MyGov — Entrepreneurship FAQ: https://my.gov.uz/en/faq/5e07def6-850b-4919-9f9b-4f8eb12bfbe7
- Lex.uz — legislation and explanatory material: https://lex.uz/

This is a planning note, not a legal opinion or a recommendation to select a specific legal form.

## 13. Risks and open decisions

| Risk / open item | Required treatment |
|---|---|
| Proposed prices may not cover delivery cost | Build a cost/time model before publishing tariffs |
| No verified portfolio yet | Use labelled demo work; collect consent for real case studies |
| Trilingual content quality | Assign translation and proofreading ownership |
| Payment-provider onboarding | Confirm merchant eligibility, official API docs and credentials |
| Legal and tax compliance | Local professional review before launch |
| Existing repository is not a complete website/CRM | Architecture and implementation phases must reconcile or isolate legacy modules |
| Team capacity is initially limited | Limit concurrent projects and define subcontractor controls |
| Scope creep | Written acceptance criteria and change-request workflow |

## 14. Acceptance checklist for Phase 03

- [x] Target customer segments and value proposition documented.
- [x] Service catalogue and provisional price ranges documented.
- [x] Revenue model and sales funnel documented.
- [x] Public sitemap and page requirements documented.
- [x] CRM modules, logical entities and role model documented.
- [x] Lead-source and integration rules documented.
- [x] Delivery workflow, operational gates and approval boundaries documented.
- [x] Official Uzbekistan business-registration references included with legal caveat.
- [ ] Owner approves final public prices and package limits.
- [ ] Owner approves legal form, tax model and final legal pages with qualified local specialists.
- [ ] Phase 04 design system and UI/UX mockups produced.

## 15. Next phase

**Phase 04 — Design system and UI/UX:** establish brand tokens, typography, colour palette, components, responsive layouts and high-fidelity page mockups for home, service detail, pricing/calculator, portfolio, contact and CRM dashboard. All mockups remain design artifacts until implementation is explicitly started.
