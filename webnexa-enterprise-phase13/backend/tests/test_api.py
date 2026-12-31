import os
os.environ["DATABASE_URL"] = "sqlite:///./test_webnexa.db"
os.environ["CORS_ORIGINS"] = "http://localhost:3000"

from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_create_lead():
    with TestClient(app) as client:
        response = client.post("/api/v1/leads", json={
            "name": "Test Client", "contact": "client@example.com",
            "message": "I need a corporate website for my business.", "language": "EN"
        })
        assert response.status_code == 201
        assert response.json()["status"] == "new"

def test_invalid_contact_rejected():
    with TestClient(app) as client:
        response = client.post("/api/v1/leads", json={
            "name": "Test Client", "contact": "not-a-contact",
            "message": "I need a corporate website for my business."
        })
        assert response.status_code == 422

def test_admin_routes_require_authentication():
    with TestClient(app) as client:
        response = client.get('/api/v1/admin/dashboard')
        assert response.status_code == 401

def test_finance_routes_require_authentication():
    with TestClient(app) as client:
        for path in ("summary", "services", "quotes", "contracts", "invoices", "payments", "expenses"):
            response = client.get(f"/api/v1/admin/finance/{path}")
            assert response.status_code == 401


def test_document_export_routes_require_authentication():
    with TestClient(app) as client:
        for path in ("quotes/1/pdf", "contracts/1/pdf", "reports/export.csv"):
            response = client.get(f"/api/v1/admin/finance/{path}")
            assert response.status_code == 401


def test_operations_routes_require_authentication():
    with TestClient(app) as client:
        assert client.get("/api/v1/admin/operations/overview").status_code == 401
        assert client.get("/api/v1/admin/crm/assignees").status_code == 401
        assert client.get("/api/v1/admin/operations/notifications").status_code == 401
        assert client.post("/api/v1/admin/operations/notifications", json={
            "channel": "email", "recipient": "test@example.com",
            "subject": "Test", "body": "Test message"
        }).status_code == 401
        assert client.post("/api/v1/admin/leads/1/convert", json={}).status_code == 401
        assert client.patch("/api/v1/admin/crm/tasks/1/assignment", json={
            "assignee_id": 1
        }).status_code == 401


def test_analytics_endpoint_requires_authentication():
    with TestClient(app) as client:
        assert client.get("/api/v1/admin/analytics/overview").status_code == 401
        assert client.get("/api/v1/admin/analytics/overview?from_date=2026-12-31&to_date=2026-12-01").status_code == 401


def test_phase13_accounting_routes_require_authentication():
    with TestClient(app) as client:
        assert client.get("/api/v1/admin/accounting/tax-rules").status_code == 401
        assert client.post("/api/v1/admin/accounting/tax-rules", json={
            "code": "TEST", "name": "Test", "rate_bps": 1200
        }).status_code == 401
        assert client.get("/api/v1/admin/accounting/payroll").status_code == 401
        assert client.get("/api/v1/admin/accounting/employees").status_code == 401
        assert client.post("/api/v1/admin/accounting/payroll", json={
            "employee_id": 1, "period": "2026-12", "base_salary": 100000,
            "income_tax_bps": 1200, "employer_contribution_bps": 1500
        }).status_code == 401
        assert client.get("/api/v1/admin/accounting/cash-flow").status_code == 401
