import pytest
from pydantic import ValidationError
from app.schemas.documents import DocumentCreate, DocumentVersionIntentCreate

def test_document_category_is_allowlisted():
    assert DocumentCreate(title="Brief", category="report").category == "report"
    with pytest.raises(ValidationError):
        DocumentCreate(title="Brief", category="unknown")

def test_version_intent_rejects_unsupported_type_and_oversize():
    with pytest.raises(ValidationError):
        DocumentVersionIntentCreate(original_filename="bad.exe", declared_mime_type="application/x-msdownload",
            declared_size_bytes=100, sha256="a" * 64)
    with pytest.raises(ValidationError):
        DocumentVersionIntentCreate(original_filename="large.pdf", declared_mime_type="application/pdf",
            declared_size_bytes=26 * 1024 * 1024, sha256="a" * 64)

def test_version_intent_requires_sha256():
    with pytest.raises(ValidationError):
        DocumentVersionIntentCreate(original_filename="file.pdf", declared_mime_type="application/pdf",
            declared_size_bytes=100, sha256="not-a-hash")
