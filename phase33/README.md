# WEBNEXA — Phase 33: CI Failure Diagnosis & Repair

## Verified Phase 32 failure
GitHub Actions run 52874371653 failed in `actions/setup-python@v5`, before dependency installation or tests. The exact log error was:
`No file ... matched to [**/requirements.txt or **/pyproject.toml]`.
The workflow enabled pip caching but the repository stores dependencies at `phase31/requirements-test.txt`.

## Repair
Removed pip caching from setup-python. This avoids cache dependency-file discovery and lets the explicit pip install step install the test requirements. The PostgreSQL service started and passed its health check in the failed run; no PostgreSQL tests ran because setup-python failed first.

## Scope and safety
This phase only changes CI configuration and adds static checks. It does not alter production databases, apply migrations, deploy workers, or call the ledger posting API.

## Acceptance
A new GitHub Actions run must complete successfully. A green static test alone is not acceptance for the PostgreSQL integration suite.
