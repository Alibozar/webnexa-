# Phase 12 — Contracts and Delivery Workflow

## Delivered
- Contract records linked to projects and clients, with unique contract numbers and a stored content snapshot.
- Controlled contract lifecycle: draft → sent → accepted/rejected/expired.
- Contract acceptance requires a named representative and evidence reference; timestamp is recorded.
- Project work orders with controlled delivery lifecycle: requested → approved → in_progress → review → delivered → accepted, with rejection/rework and cancellation paths.
- Project ownership scope for developer reads and work-order status updates.
- New Alembic migration 0007_contracts_work_orders.

## API
- POST /api/v1/delivery/contracts
- GET /api/v1/delivery/contracts
- PATCH /api/v1/delivery/contracts/{contract_id}/status
- POST /api/v1/delivery/projects/{project_id}/orders
- GET /api/v1/delivery/projects/{project_id}/orders
- PATCH /api/v1/delivery/orders/{order_id}/status

## Legal and operational boundaries
The acceptance fields are an internal manual record, not a cryptographic electronic signature or proof of legal identity. No qualified e-signature provider, certificate, timestamp authority, contract PDF generation, document storage, file upload, client portal, or email/Telegram notification is connected. Contract text is stored as a database snapshot; editing creates no version history in this phase. Legal templates and enforceability require review against applicable Uzbekistan law before customer use.

## Verification
Source and migration files were reviewed after commit. Tests, PostgreSQL migration, API runtime, file upload, and end-to-end client workflow were not executed. Production services were not accessed.
