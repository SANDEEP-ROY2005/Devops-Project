"""Integration tests verifying Flask routes interact properly with SQLite."""

from __future__ import annotations

import pytest

from app.models import get_all_tasks, get_task_by_id

pytestmark = pytest.mark.integration


def test_homepage_and_health_integration(client):
    """Homepage renders HTML shell and health endpoint checks database."""
    home_res = client.get("/")
    assert home_res.status_code == 200
    assert b"TaskFlow" in home_res.data
    assert b"Pending Tasks" in home_res.data
    assert b"Completed Tasks" in home_res.data

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.get_json() == {"status": "healthy", "database": "connected"}


def test_create_and_retrieve_task_persists_in_sqlite(app, client):
    """Creating a task via API stores it in SQLite and returns it via GET."""
    post_res = client.post(
        "/api/tasks",
        json={
            "title": "Configure Docker",
            "description": "Write Dockerfile and Compose file",
            "priority": "high",
        },
    )
    assert post_res.status_code == 201
    created = post_res.get_json()["task"]

    db_task = get_task_by_id(app.config["DATABASE"], created["id"])
    assert db_task is not None
    assert db_task["title"] == "Configure Docker"
    assert db_task["priority"] == "high"

    get_res = client.get("/api/tasks")
    assert get_res.status_code == 200
    payload = get_res.get_json()
    assert payload["total"] == 1
    assert payload["pending"] == 1
    assert payload["completed"] == 0
    assert payload["tasks"][0]["id"] == created["id"]


def test_update_completion_and_status_filtering(app, client):
    """Marking tasks complete updates SQLite and separate status filters."""
    r1 = client.post("/api/tasks", json={"title": "Task A"}).get_json()["task"]
    r2 = client.post("/api/tasks", json={"title": "Task B"}).get_json()["task"]

    put_res = client.put(f"/api/tasks/{r1['id']}", json={"completed": True})
    assert put_res.status_code == 200
    assert put_res.get_json()["task"]["completed"] is True

    pending_res = client.get("/api/tasks?status=pending")
    completed_res = client.get("/api/tasks?status=completed")
    assert [t["id"] for t in pending_res.get_json()["tasks"]] == [r2["id"]]
    assert [t["id"] for t in completed_res.get_json()["tasks"]] == [r1["id"]]

    db_tasks = get_all_tasks(app.config["DATABASE"])
    assert len(db_tasks) == 2


def test_delete_task_removes_row_from_sqlite(app, client):
    """Deleting a task via API removes the record from SQLite."""
    created = client.post("/api/tasks", json={"title": "Delete me"}).get_json()["task"]

    del_res = client.delete(f"/api/tasks/{created['id']}")
    assert del_res.status_code == 200
    assert get_task_by_id(app.config["DATABASE"], created["id"]) is None

    list_res = client.get("/api/tasks")
    assert list_res.get_json()["total"] == 0
