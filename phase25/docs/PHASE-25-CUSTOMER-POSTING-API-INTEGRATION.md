# Phase 25 — Customer Invoice & Receipt Posting API Integration

## Scope
Connects Phase 24's deterministic customer invoice and receipt payload builders to the Phase 22 operational posting endpoint through an injected transport.

## Delivered
- `submit_customer_invoice(...)` and `submit_customer_receipt(...)`.
- Both target `POST /api/v1/admin/ledger/operational-postings`.
- Deterministic idempotency keys are generated from source type, source ID, event type, and event version.
- Transport failures, API-declared errors, malformed responses, and responses without a posting identifier are rejected explicitly.
- Transport injection keeps credentials, HTTP client setup, network policy, and retry policy in the host application.

## Integration contract
The injected callable receives `(path, payload, idempotency_key)` and must perform the authenticated HTTP POST. The host must pass the key using the operational API's agreed idempotency header/field and must enforce the `ledger:manage` permission.

## Important limits
This module is an integration adapter, not a full customer-domain route implementation. It does not change customer invoice/receipt database records, allocate partial receipts, calculate tax, or create a distributed transaction. The host application must coordinate source-record state and posting outcome, persist retry state, and reconcile ambiguous network timeouts. No credentials, production API calls, migrations, or deployment were performed.
