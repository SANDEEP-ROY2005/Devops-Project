"""API contract tests for /api/tasks endpoints."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.api


def test_get_tasks_empty_list(client):
    """GET /api/tasks returns empty list and zero counts initially."""
    res = client.get("/api/tasks")
    assert res.status_code == 200
    data = res.get_json()
    assert data == {"tasks": [], "total": 0, "pending": 0, "completed": 0}


def test_get_tasks_invalid_status_filter(client):
    """GET /api/tasks?status=unknown returns 400."""
    res = client.get("/api/tasks?status=unknown")
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_post_task_valid_and_invalid_inputs(client):
    """POST /api/tasks creates valid tasks and rejects malformed payloads."""
    bad_json = client.post("/api/tasks", data="not-json", content_type="application/json")
    assert bad_json.status_code == 400

    empty_title = client.post("/api/tasks", json={"title": "   "})
    assert empty_title.status_code == 400
    assert "error" in empty_title.get_json()

    bad_priority = client.post("/api/tasks", json={"title": "Test", "priority": "critical"})
    assert bad_priority.status_code == 400

    good = client.post(
        "/api/tasks",
        json={"title": "API Test Task", "description": "Verify 201", "priority": "medium"},
    )
    assert good.status_code == 201
    body = good.get_json()
    assert body["message"] == "Task created successfully."
    assert body["task"]["title"] == "API Test Task"
    assert body["task"]["completed"] is False


def test_get_single_task_found_and_not_found(client):
    """GET /api/tasks/<id> handles existing and missing IDs."""
    created = client.post("/api/tasks", json={"title": "Find me"}).get_json()["task"]

    ok_res = client.get(f"/api/tasks/{created['id']}")
    assert ok_res.status_code == 200
    assert ok_res.get_json()["task"]["id"] == created["id"]

    missing_res = client.get("/api/tasks/99999")
    assert missing_res.status_code == 404


def test_put_task_update_validation_and_missing(client):
    """PUT /api/tasks/<id> validates payload and handles nonexistent tasks."""
    created = client.post("/api/tasks", json={"title": "Original"}).get_json()["task"]
    task_id = created["id"]

    empty_payload = client.put(f"/api/tasks/{task_id}", json={})
    assert empty_payload.status_code == 400

    invalid_fields = client.put(f"/api/tasks/{task_id}", json={"unknown": 123})
    assert invalid_fields.status_code == 400

    bad_completed = client.put(f"/api/tasks/{task_id}", json={"completed": "yes"})
    assert bad_completed.status_code == 400

    updated = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "Edited", "description": "Updated desc", "completed": True},
    )
    assert updated.status_code == 200
    task = updated.get_json()["task"]
    assert task["title"] == "Edited"
    assert task["description"] == "Updated desc"
    assert task["completed"] is True

    not_found = client.put("/api/tasks/99999", json={"title": "Nope"})
    assert not_found.status_code == 404


def test_delete_task_found_and_not_found(client):
    """DELETE /api/tasks/<id> deletes once and returns 404 thereafter."""
    created = client.post("/api/tasks", json={"title": "Removable"}).get_json()["task"]
    task_id = created["id"]

    first_delete = client.delete(f"/api/tasks/{task_id}")
    assert first_delete.status_code == 200
    assert first_delete.get_json()["id"] == task_id

    second_delete = client.delete(f"/api/tasks/{task_id}")
    assert second_delete.status_code == 404
