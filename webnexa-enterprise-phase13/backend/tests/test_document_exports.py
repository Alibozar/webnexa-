from types import SimpleNamespace
from app.document_exports import quote_pdf, contract_pdf, finance_csv


def test_quote_pdf_is_valid_pdf_and_contains_document_marker():
    quote = SimpleNamespace(quote_number="Q-TEST-01", title="Veb-sayt ishlab chiqish", amount=1500000,
                            currency="UZS", status="draft", valid_until="2027-01-15", notes="Sinov")
    client = SimpleNamespace(company_name="Test MChJ", contact_name="Ali Valiyev", email="a@example.com", phone="+998901234567")
    content = quote_pdf(quote, client)
    assert content.startswith(b"%PDF")
    assert len(content) > 1000


def test_contract_pdf_is_valid_pdf():
    contract = SimpleNamespace(contract_number="CTR-TEST-01", title="CRM ishlab chiqish", amount=5000000,
                               currency="UZS", status="draft", signed_date="", project_id=None)
    client = SimpleNamespace(company_name="Test MChJ", contact_name="Ali Valiyev", email="", phone="")
    content = contract_pdf(contract, client)
    assert content.startswith(b"%PDF")
    assert len(content) > 1000


def test_finance_csv_has_utf8_bom_and_all_record_types():
    invoice = SimpleNamespace(id=1, invoice_number="INV-1", issued_date="2026-12-31", client_id=3,
                              currency="UZS", amount=100, status="issued", project_id=None)
    payment = SimpleNamespace(invoice_id=1, paid_date="2026-12-31", currency="UZS", amount=50,
                              method="bank")
    expense = SimpleNamespace(expense_date="2026-12-31", currency="UZS", amount=20,
                              category="Hosting", project_id=None)
    client = SimpleNamespace(id=3, company_name="Test MChJ")
    result = finance_csv([invoice], [payment], [expense], [client])
    assert result.startswith(bytes([0xEF, 0xBB, 0xBF]))
    text = result.decode("utf-8-sig")
    assert "invoice" in text and "payment" in text and "expense" in text
