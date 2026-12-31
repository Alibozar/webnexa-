# Phase 14 — Secure Document Management

## Delivered
- Added project document metadata, immutable numbered version records and append-only document audit events.
- Added staff endpoints to create document metadata and register a version upload intent.
- Added a client endpoint scoped to the authenticated client's own project; it returns only versions explicitly marked `available`.
- Input schema allowlists declared MIME types and caps declared size at 25 MiB. SHA-256 format is validated.
- Migration `0009_document_management` follows `0008_client_portal`.

## Security boundary
This phase does **not** accept file bytes, write to a filesystem/object store, generate signed URLs, or mark files clean. A version intent remains `awaiting_storage`; the client endpoint therefore exposes no version until a separately secured storage and malware-scanning pipeline is integrated. Client-provided MIME, size and hash are declarations, not proof of file contents. A future worker must independently inspect magic bytes, recompute the hash, scan malware, and only then transition the record to available through a trusted service identity.

No storage credentials, malware scanner, Cloudflare R2/S3 bucket, production data, DNS or deployment were accessed. No actual files are exchanged in this phase.
## API
- `POST /api/v1/documents/projects/{project_id}` — staff creates document metadata.
- `POST /api/v1/documents/{document_id}/versions` — staff registers immutable version metadata/upload intent.
- `GET /api/v1/documents/projects/{project_id}` — client lists only available documents for own project.
## Remaining
- Configure private object storage and lifecycle/retention policies.
- Implement one-time upload authorization, file-byte validation, malware scanning and quarantine.
- Add trusted scanner callback/worker and secure temporary downloads.
- Add document version/audit read UI, retention/legal hold, encryption/key management, and integration tests for cross-client isolation.
- Execute tests and migration against disposable PostgreSQL before production.
