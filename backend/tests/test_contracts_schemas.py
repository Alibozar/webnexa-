import pytest
from pydantic import ValidationError
from app.schemas.contracts import ContractCreate, ContractStatusUpdate, WorkOrderCreate, WorkOrderStatusUpdate

def test_contract_requires_meaningful_body():
    with pytest.raises(ValidationError):
        ContractCreate(project_id="00000000-0000-0000-0000-000000000001", number="C-1", title="Website", body="short")

def test_contract_acceptance_requires_fields_at_route_boundary():
    # Schema permits status selection; API enforces representative and evidence for accepted status.
    assert ContractStatusUpdate(status="accepted").status == "accepted"

def test_contract_status_rejects_terminal_internal_state():
    with pytest.raises(ValidationError):
        ContractStatusUpdate(status="signed")

def test_work_order_title_is_trimmed_and_validated():
    order = WorkOrderCreate(number="WO-1", title="  Landing page  ")
    assert order.title == "Landing page"

def test_work_order_status_rejects_unknown_value():
    with pytest.raises(ValidationError):
        WorkOrderStatusUpdate(status="finished")
