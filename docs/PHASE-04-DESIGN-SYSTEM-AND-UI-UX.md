# PHASE 04 — WEBNEXA DESIGN SYSTEM & UI/UX SPECIFICATION

**Status:** Concept baseline — requires owner approval before implementation  
**Date:** 2026-12-31  
**Repository:** Alibozar/webnexa- · branch: main  
**Scope:** Visual direction, design tokens, component inventory, responsive behaviour, page-level UX and design QA. No frontend code or production deployment is included.

## 1. Design direction

**Concept:** modern, confident, technology-focused digital studio.

- Dark navy foundation with cyan primary accent and violet secondary accent.
- High-contrast typography, generous spacing, restrained glow effects and subtle gradients.
- Rounded cards and clear content hierarchy; avoid excessive glassmorphism and decorative animation.
- Visual tone: capable, approachable and transparent rather than overly futuristic.
- Primary language: Uzbek Latin. Russian and English versions must preserve layout quality and meaning.
- Use real project imagery only when permission exists. Until then, portfolio cards must be labelled “Demo loyiha”.

The concept mockup is a visual direction sample, not a final approved production design. Any text rendered inside the illustrative mockup must be proofread and replaced with real CMS content before launch.

## 2. Brand token proposal

### Colour tokens

| Token | Proposed value | Usage |
|---|---|---|
| --color-bg | #080D20 | Main background |
| --color-surface | #111827 | Cards / panels |
| --color-surface-raised | #18233B | Elevated surfaces |
| --color-primary | #00D4FF | Primary CTA / links |
| --color-secondary | #8B5CF6 | Secondary accent |
| --color-text | #F8FAFC | Main text |
| --color-muted | #A7B1C5 | Secondary text |
| --color-border | #334155 | Dividers / outlines |
| --color-success | #16A34A | Success state |
| --color-warning | #D97706 | Warning state |
| --color-danger | #DC2626 | Error state |

Colour contrast must be measured for each text/background combination before release. Do not use colour as the only way to convey state.

### Typography

- Primary family: Inter or Manrope, subject to licensing and font delivery review.
- Headings: 700–800 weight; body: 400–500; UI labels: 500–600.
- Desktop H1: 48–64 px; tablet H1: 40–48 px; mobile H1: 32–40 px.
- Body text: 16–18 px; secondary metadata: no smaller than 14 px for essential content.
- Line height: 1.45–1.65 for body text; 1.1–1.25 for large headings.
- Use a robust fallback font stack and test Uzbek apostrophes, Cyrillic, Latin and English glyphs.

### Spacing and shape

Use a 4 px base spacing scale: 4, 8, 12, 16, 24, 32, 48, 64, 80, 96 px.
- Card radius: 16–20 px.
- Button radius: 12–999 px depending on primary/secondary style.
- Border: 1 px neutral border; reserve glow for focus or selected state.
- Content max width: approximately 1200–1280 px.
- Desktop side gutters: 32–48 px; mobile gutters: 20–24 px.

## 3. Component system

Required reusable components:
- Header / desktop navigation / mobile drawer
- Primary, secondary and text buttons
- Language selector
- Service card
- Pricing card and feature comparison row
- Portfolio card with Demo label
- Testimonial component (hidden until verified and permissioned content exists)
- Process stepper
- FAQ accordion
- Contact / quote form field, select, validation and consent
- Calculator step, progress indicator and estimate summary
- Breadcrumbs
- Blog card and article metadata
- Footer and social/contact links
- Toast, alert, empty state, loading skeleton and error state
- CRM sidebar, top bar, KPI card, data table, filter, status badge, timeline, modal and pagination

Components must have documented variants, states, keyboard behaviour and responsive rules. Avoid creating one-off controls where a reusable component is appropriate.

## 4. Public website page layouts

### 4.1 Home
1. Header: logo, services, pricing, portfolio, about, contact, language and primary CTA.
2. Hero: concise promise, short supporting copy, CTA and product/website visual.
3. Trust/value strip: only factual, supportable statements.
4. Main services grid.
5. How we work: 4–6 steps.
6. Pricing preview with “from” labels and scope disclaimer.
7. Portfolio preview with explicit Demo labels where applicable.
8. FAQ preview.
9. Final enquiry CTA.
10. Footer with contacts, legal links and language navigation.

### 4.2 Service detail
- Breadcrumb and service-specific H1.
- Customer problem and expected outcome.
- Deliverables and inclusions.
- Process and indicative timeline.
- Optional package / price range with exclusions.
- Related work (verified or labelled demo).
- FAQ and service-specific CTA.

### 4.3 Pricing and calculator
- Compare package scope in a responsive table/card layout.
- Clearly identify limits: pages, languages, content entry, revisions, integrations and support.
- Calculator should use progressive disclosure, show an estimate range, and explain that final quotation follows discovery.
- Preserve user inputs only with appropriate notice and consent.
- Do not silently add recurring charges or third-party fees.

### 4.4 Portfolio
- Filter by service category.
- Each case study must show role, scope, delivered features and approved images.
- If no real project can be published, show clearly labelled concept work only.
- Do not invent client names, outcomes, testimonials or metrics.

### 4.5 Contact and quote
- Short form first; optional details can be collected later.
- Show expected response window only after operational capacity is confirmed.
- Provide alternative Telegram, phone and email contact paths.
- Accessible inline validation and clear success/failure states.
- Consent text links to reviewed privacy notice.

## 5. CRM dashboard visual architecture

### Desktop shell
- Persistent left navigation with collapsible state.
- Top bar: global search, notifications, profile and locale.
- Main content with page title, breadcrumbs, filters and primary action.
- KPI cards at top; charts and tables below.
- Use consistent status labels and explicit currency (UZS).

### CRM home
- New leads, active projects, open proposals and overdue tasks.
- Sales pipeline summary.
- Upcoming milestones and tasks.
- Financial snapshot with invoice amount separated from received payments and expenses.
- All numbers must come from real database queries; no placeholder metrics in production.

### Core screens
- Leads: source, status, owner, created date, last activity, filters and detail timeline.
- Clients: organisation/person, contacts, linked projects and financial documents.
- Proposals: version, status, amount, validity and approval history.
- Projects: milestones, tasks, files, team and customer acceptance.
- Finance: invoices, payments, expenses, refunds and reconciliation.
- Reports: date range, source, service, team and export permissions.
- Settings: services, package rules, users, roles, integrations and audit log.

### Mobile CRM
- Bottom navigation or compact drawer for key sections.
- Tables become stacked record cards or horizontally scrollable only where necessary.
- Critical actions remain reachable with touch targets of at least 44 × 44 px.
- Do not expose sensitive financial details on lock-screen notifications.

## 6. Responsive breakpoints

Proposed breakpoints (validate against actual content):
- Small mobile: 320–374 px
- Mobile: 375–767 px
- Tablet: 768–1023 px
- Desktop: 1024–1439 px
- Wide desktop: 1440 px and above

Rules:
- No horizontal page overflow at 320 px.
- Navigation becomes a keyboard-accessible drawer on mobile.
- Multi-column grids collapse to one column on narrow screens.
- Pricing comparison switches to labelled package cards on mobile.
- Images use responsive sources, fixed aspect ratios where appropriate and lazy loading below the fold.
- Avoid hover-only interactions; provide touch and keyboard equivalents.

## 7. Interaction and accessibility requirements

- Semantic headings and landmarks; one meaningful H1 per page.
- Full keyboard navigation and visible focus indicator.
- Form labels, instructions and errors associated programmatically.
- Accessible names for icon-only buttons.
- Respect reduced-motion preference; no essential information depends on animation.
- Maintain readable contrast and scalable text.
- Do not use colour alone for success/error/selection.
- Provide loading, empty, error and success states for asynchronous actions.
- Confirm destructive CRM actions and record them in audit history.
- Use accessible dialog focus management and Escape behaviour.

Target WCAG 2.2 AA as the design and test baseline; actual conformance requires implementation and testing.

## 8. Image and content direction

- Hero: high-quality original device/product composition or a genuine approved project screenshot.
- Service cards: consistent line icons or original illustrations.
- Portfolio: actual screenshots with customer permission; demo concepts visibly labelled.
- Team photos: only real team members who consent.
- Avoid generic stock photos that imply a customer relationship or completed project.
- Use descriptive alt text for meaningful images; decorative images receive empty alt text.
- Compress and serve modern formats where supported; preserve image quality.

## 9. Design QA checklist

- [ ] Brand owner approves logo, colours and typography.
- [ ] All key pages designed for desktop, tablet and mobile.
- [ ] UZ/RU/EN content fit checked, including long Russian labels.
- [ ] 320 px width and zoom/reflow checked.
- [ ] Keyboard and focus states specified.
- [ ] Contrast checked for text, controls and status states.
- [ ] Forms include validation, consent and failure/success states.
- [ ] CRM roles and sensitive data visibility reflected in screens.
- [ ] Demo portfolio labels visible.
- [ ] Pricing scope and exclusions readable.
- [ ] No fabricated metrics, testimonials or client logos.
- [ ] Final copy reviewed before frontend implementation.

## 10. Phase 04 deliverables and boundaries

Deliverables:
1. Design direction and token proposal.
2. Component inventory and interaction requirements.
3. Home, service, pricing/calculator, portfolio, contact and CRM dashboard layout specifications.
4. Responsive and accessibility rules.
5. One concept board / UI mockup image for review.

Not included:
- Production-ready Figma source file or editable design library.
- Frontend implementation, backend, CRM functionality or real integrations.
- Final approved brand identity or legally reviewed content.
- Performance or accessibility certification.

## 11. Next phase

**Phase 05 — Frontend foundation and public website implementation plan:** reconcile the current repository, decide whether existing backend modules are retained or isolated, select a compatible frontend stack, define routing/i18n/design tokens, and implement only after architecture and owner approval. Production deployment remains separately gated.
