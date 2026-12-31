# WEBNEXA Phase 34 — PostgreSQL Test Dependency & Test Path Fixes

## Verified CI findings
The Phase 32 workflow run 52874542973 reached test collection after the Python setup and dependency installation succeeded. It then exposed two independent collection errors:

1. SQLAlchemy async engine import failed because `greenlet` was not installed. The test requirements listed plain SQLAlchemy rather than the asyncio extra.
2. `phase32/tests/test_phase32_ci.py` resolved the workflow path beneath `phase32/.github`; the workflow actually lives at repository root `.github/workflows`.

## Changes
- Install `SQLAlchemy[asyncio]>=2.0` and explicitly include `greenlet>=3.0` in Phase 31 test requirements.
- Correct Phase 32 test workflow path to use the repository root.
- Preserve the disposable PostgreSQL service and integration test invocation.

## Acceptance
The next GitHub Actions run must show actual PostgreSQL integration test execution and a successful conclusion. These changes do not affect production systems.
