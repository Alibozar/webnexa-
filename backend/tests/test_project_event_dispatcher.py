import pytest

from app.services.project_event_dispatcher import _notification_content, process_project_event_batch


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
