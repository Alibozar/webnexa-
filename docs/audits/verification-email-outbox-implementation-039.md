# Phase 39 — Encrypted transactional email verification outbox

## Implemented
- Added `verification_email_outbox` table and Alembic revision `0018_verification_email_outbox`.
- Email request now writes the verification challenge and encrypted outbox payload in the same database transaction; it no longer sends SMTP inside the API request.
- Fernet encryption/decryption helpers use a dedicated `VERIFICATION_TOKEN_ENCRYPTION_KEY` setting.
- Notification worker processes the verification outbox, retries transient failures with bounded exponential backoff, and clears ciphertext after successful delivery or dead-lettering.
- Error records store exception class names only, not provider exception text or token contents.
- Added cryptography dependency and mounted the dedicated secret into API and worker services.
- Added unit tests for encryption round-trip, tamper rejection, and missing-key behavior.

## Required host setup before deployment
Generate a Fernet key using the installed backend dependency:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```
Store the generated value in the host secret file `verification_token_encryption_key`, with restrictive permissions and readable by the API and worker container UIDs. Do not commit the key, paste it into chat, or reuse the JWT/SMTP secret. Back it up securely: losing it makes queued ciphertext undecryptable. Rotating it requires a coordinated decrypt-and-re-encrypt procedure for pending rows.

## Delivery semantics and limitations
- Challenge and outbox enqueue are atomic in PostgreSQL.
- SMTP is an external side effect. If SMTP accepts a message and the worker crashes before recording delivery, a retry can send a duplicate. This is at-least-once delivery, not exactly-once.
- The worker holds a row lock while sending SMTP; a durable lease/claim model would reduce long-held transactions and is a future hardening item.
- A dead-lettered outbox row has ciphertext cleared; the user must request a new verification email after operational review.
- PostgreSQL integration and runtime worker tests still need a configured test database and CI execution.

## Acceptance
PARTIAL — encrypted transactional enqueue and worker retry path are implemented in the branch. CI and live PostgreSQL verification are pending. No production secrets were created, no migration was applied, and no deployment was performed.
