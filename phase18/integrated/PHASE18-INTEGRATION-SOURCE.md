# Phase 18 integration source snapshot

The complete local working snapshot is included in the downloadable Phase 18 archive. Key integrated changes:
- backend/app/main.py imports SupplierBill, SupplierBillPayment, SupplierBillCreate, SupplierBillPaymentCreate, and Phase 18 validators.
- GET /api/v1/admin/receivables/aging
- GET /api/v1/admin/payables/bills
- POST /api/v1/admin/payables/bills
- POST /api/v1/admin/payables/bills/{bill_id}/payments
- backend/app/models.py defines supplier_bills and supplier_bill_payments.
- backend/app/admin_schemas.py defines SupplierBillCreate and SupplierBillPaymentCreate.
- backend/migrations/versions/0010_receivables_payables.py follows 0009_bank_reconciliation.
- API writes require finance:manage and record audit events; reads require finance:read.

Verification from extracted archive: 38 backend tests passed with PYTHONPATH=. from backend/. The repository's phase18 folder is a source-change manifest, not a duplicate full application snapshot. The complete main.py, models.py and schema files remain in the archive.
