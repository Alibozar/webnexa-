# WEBNEXA frontend foundation

First public-site frontend scaffold.

## Stack
- Next.js App Router
- React and TypeScript
- Tailwind CSS v4 PostCSS integration
- Custom CSS design tokens and responsive components

## Local development
Requires Node.js 20.9 or later. Install dependencies with npm install, then run npm run dev. Open http://localhost:3000/uz.

## Routes
- /uz, /ru, /en
- /[locale]/services
- /[locale]/pricing
- /[locale]/portfolio
- /[locale]/contact

## Prototype limitations
- Contact form is intentionally non-submitting and does not store personal data.
- No CRM, backend API, payment, email or Telegram integration is connected.
- Only core navigation/hero messaging is translated; other page content still needs complete UZ/RU/EN localization.
- Price ranges are provisional and require owner approval.
- Portfolio items are labelled demo concepts.
- Do not deploy or connect production services without separate approval.

## Verification
Run npm install, npm run lint and npm run build in a Node.js 20.9+ environment before release. These commands have not been run as part of this GitHub-only commit.