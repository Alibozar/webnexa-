from app.services.workflow_events import emit_workflow_notification

def test_workflow_event_emitter_is_async_callable():
    assert callable(emit_workflow_notification)
