"""Unit tests for task model validation and CRUD functions."""

from __future__ import annotations

import pytest

from app.models import (
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    TaskValidationError,
    check_db_health,
    create_task,
    delete_task,
    get_all_tasks,
    get_task_by_id,
    mark_task_completed,
    update_task,
    validate_task_input,
)

pytestmark = pytest.mark.unit


def test_validate_task_input_valid():
    """Valid inputs are stripped and normalized."""
    cleaned = validate_task_input(
        title="  Write unit tests  ",
        description="  Cover edge cases  ",
        priority="HIGH",
    )
    assert cleaned == {
        "title": "Write unit tests",
        "description": "Cover edge cases",
        "priority": "high",
    }


@pytest.mark.parametrize("bad_title", ["", "   ", None, 123])
def test_validate_task_input_invalid_title(bad_title):
    """Empty, whitespace-only, missing, or non-string titles raise TaskValidationError."""
    with pytest.raises(TaskValidationError):
        validate_task_input(title=bad_title)


def test_validate_task_input_title_too_long():
    """Titles exceeding MAX_TITLE_LENGTH are rejected."""
    with pytest.raises(TaskValidationError):
        validate_task_input(title="x" * (MAX_TITLE_LENGTH + 1))


def test_validate_task_input_description_too_long():
    """Descriptions exceeding MAX_DESCRIPTION_LENGTH are rejected."""
    with pytest.raises(TaskValidationError):
        validate_task_input(
            title="Valid title",
            description="d" * (MAX_DESCRIPTION_LENGTH + 1),
        )


@pytest.mark.parametrize("bad_priority", ["urgent", "", None, 42])
def test_validate_task_input_invalid_priority(bad_priority):
    """Invalid priority values raise TaskValidationError."""
    with pytest.raises(TaskValidationError):
        validate_task_input(title="Valid title", priority=bad_priority)


def test_create_task_success(db_path):
    """create_task persists a pending task with timestamps."""
    task = create_task(db_path, "Buy groceries", "Milk and bread", "low")
    assert task["id"] == 1
    assert task["title"] == "Buy groceries"
    assert task["description"] == "Milk and bread"
    assert task["priority"] == "low"
    assert task["completed"] is False
    assert task["created_at"]
    assert task["updated_at"]


def test_update_task_fields(db_path):
    """update_task updates only provided fields and preserves others."""
    created = create_task(db_path, "Initial title", "Initial desc", "medium")
    updated = update_task(db_path, created["id"], title="Updated title", priority="high")

    assert updated is not None
    assert updated["title"] == "Updated title"
    assert updated["description"] == "Initial desc"
    assert updated["priority"] == "high"
    assert updated["completed"] is False


def test_update_missing_task_returns_none(db_path):
    """Updating a nonexistent task ID returns None."""
    result = update_task(db_path, 9999, title="Ghost task")
    assert result is None


def test_mark_task_completed_and_pending(db_path):
    """mark_task_completed toggles task state between completed and pending."""
    created = create_task(db_path, "Deploy app")

    completed = mark_task_completed(db_path, created["id"], completed=True)
    assert completed is not None
    assert completed["completed"] is True

    reopened = mark_task_completed(db_path, created["id"], completed=False)
    assert reopened is not None
    assert reopened["completed"] is False


def test_delete_task_success_and_missing(db_path):
    """delete_task returns True when removed and False when absent."""
    created = create_task(db_path, "Temporary task")
    assert delete_task(db_path, created["id"]) is True
    assert get_task_by_id(db_path, created["id"]) is None
    assert delete_task(db_path, created["id"]) is False


def test_get_all_tasks_filtering(db_path):
    """get_all_tasks filters by pending and completed status."""
    t1 = create_task(db_path, "Pending task")
    t2 = create_task(db_path, "Completed task")
    mark_task_completed(db_path, t2["id"], completed=True)

    pending = get_all_tasks(db_path, status="pending")
    completed = get_all_tasks(db_path, status="completed")

    assert [t["id"] for t in pending] == [t1["id"]]
    assert [t["id"] for t in completed] == [t2["id"]]


def test_check_db_health_returns_true(db_path):
    """check_db_health succeeds on an initialized database."""
    assert check_db_health(db_path) is True
