from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT.parent / ".github/workflows/phase32-postgres-outbox-ci.yml").read_text()

def test_setup_python_does_not_require_missing_root_dependency_file():
    setup = WORKFLOW.split("uses: actions/setup-python@v5", 1)[1].split("- name: Install test dependencies", 1)[0]
    assert "cache: pip" not in setup

def test_explicit_test_requirements_install_is_preserved():
    assert "pip install -r phase31/requirements-test.txt" in WORKFLOW

def test_postgres_integration_suite_remains_enabled():
    assert "phase31/tests" in WORKFLOW
    assert "WEBNEXA_TEST_DATABASE_URL" in WORKFLOW
