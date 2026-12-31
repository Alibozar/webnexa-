import pytest

from uuid import uuid4

from app.services.project_event_dispatcher import (
    _notification_content,
    _notification_event_key,
    _parse_event_payload,
    process_project_event_batch,
)


def test_project_status_event_maps_to_notification():
    title, message = _notification_content(
        "project.status_changed.v1",
        {"project_name": "WEBNEXA", "status": "active"},
    )
    assert title == "Loyiha holati yangilandi"
    assert "WEBNEXA" in message
    assert "active" in message


def test_project_assignment_event_maps_to_notification():
    title, message = _notification_content(
        "project.assigned.v1", {"project_name": "WEBNEXA"}
    )
    assert title == "Sizga loyiha biriktirildi"
    assert "WEBNEXA" in message


def test_task_events_map_to_notification():
    for event_type in ("task.created_assigned.v1", "task.assigned.v1"):
        title, message = _notification_content(
            event_type, {"task_title": "API Gateway"}
        )
        assert title == "Sizga vazifa biriktirildi"
        assert "API Gateway" in message


def test_unknown_event_type_is_rejected():
    with pytest.raises(ValueError, match="Unsupported project event type"):
        _notification_content("project.deleted.v1", {})


@pytest.mark.asyncio
async def test_dispatch_batch_rejects_invalid_size():
    with pytest.raises(ValueError, match="batch_size"):
        await process_project_event_batch(0)



def test_event_payload_deduplicates_and_parses_recipient_uuids():
    recipient = uuid4()
    parsed, data = _parse_event_payload({
        "schema_version": 1,
        "producer": "project-service",
        "aggregate_id": str(uuid4()),
        "recipient_ids": [str(recipient), str(recipient)],
        "data": {"project_name": "WEBNEXA"},
    })
    assert parsed == [recipient]
    assert data == {"project_name": "WEBNEXA"}


@pytest.mark.parametrize("payload", [
    None,
    {"schema_version": True, "producer": "project-service", "aggregate_id": str(uuid4()), "recipient_ids": [str(uuid4())], "data": {}},
    {"schema_version": 2, "producer": "project-service", "aggregate_id": str(uuid4()), "recipient_ids": [str(uuid4())], "data": {}},
    {"schema_version": 1, "producer": "project-service", "aggregate_id": str(uuid4()), "recipient_ids": [], "data": {}},
    {"schema_version": 1, "producer": "project-service", "aggregate_id": str(uuid4()), "recipient_ids": ["not-a-uuid"], "data": {}},
    {"schema_version": 1, "producer": "project-service", "aggregate_id": str(uuid4()), "recipient_ids": [str(uuid4())], "data": []},
    {"schema_version": 1, "producer": "unknown-service", "aggregate_id": str(uuid4()), "recipient_ids": [str(uuid4())], "data": {}},
])
def test_invalid_event_payload_is_rejected(payload):
    with pytest.raises((ValueError, TypeError)):
        _parse_event_payload(payload)



def test_event_payload_json_round_trip_accepts_uuid_strings():
    from app.services.project_event_contracts import ProjectEventEnvelopeV1

    envelope = ProjectEventEnvelopeV1(
        schema_version=1,
        producer="project-service",
        aggregate_id=uuid4(),
        recipient_ids=[uuid4()],
        data={"project_name": "WEBNEXA"},
    )
    stored_payload = envelope.model_dump(mode="json")
    parsed, data = _parse_event_payload(stored_payload)
    assert parsed == envelope.recipient_ids
    assert data == envelope.data



def test_notification_event_key_is_stable_and_recipient_scoped():
    event_id = uuid4()
    recipient_a = uuid4()
    recipient_b = uuid4()

    key_a = _notification_event_key(event_id, recipient_a)
    assert key_a == _notification_event_key(event_id, recipient_a)
    assert key_a == f"outbox:{event_id}:{recipient_a}"
    assert key_a != _notification_event_key(event_id, recipient_b)
