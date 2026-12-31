import pytest
from pydantic import ValidationError
from app.schemas.lead import LeadCreate

def test_valid_uzbek_lead_payload():
    payload = LeadCreate(name="Ali Valiyev", contact="+998901234567", service="Corporate website", preferred_locale="uz", consent=True)
    assert payload.name == "Ali Valiyev"
    assert payload.consent is True

def test_locale_must_be_supported():
    with pytest.raises(ValidationError):
        LeadCreate(name="Ali Valiyev", contact="+998901234567", preferred_locale="fr", consent=True)

def test_contact_and_name_are_trimmed_and_validated():
    payload = LeadCreate(name="  Ali Valiyev  ", contact=" +998901234567 ", consent=True)
    assert payload.name == "Ali Valiyev"
    assert payload.contact == "+998901234567"

def test_long_brief_is_rejected():
    with pytest.raises(ValidationError):
        LeadCreate(name="Ali Valiyev", contact="+998901234567", brief="x" * 5001, consent=True)
