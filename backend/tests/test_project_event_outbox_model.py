from app.core.config import Settings
from app.models.project_event_outbox import ProjectEventOutbox


def test_project_event_outbox_feature_flag_defaults_off():
    assert Settings().project_event_outbox_enabled is False


def test_project_event_outbox_model_has_dispatch_contract_columns():
    columns = ProjectEventOutbox.__table__.columns
    assert {"id", "event_type", "aggregate_type", "aggregate_id", "payload",
            "status", "attempts", "next_attempt_at", "claim_token",
            "claimed_until", "last_error", "created_at", "published_at"} <= set(columns.keys())


def test_project_event_outbox_dispatch_indexes_are_registered():
    names = {index.name for index in ProjectEventOutbox.__table__.indexes}
    assert "ix_project_event_outbox_dispatch" in names
    assert "ix_project_event_outbox_claimed_until" in names



def test_notification_event_key_has_database_uniqueness_constraint():
    from app.models.notifications import Notification

    column = Notification.__table__.c.event_key
    assert column.unique is True
