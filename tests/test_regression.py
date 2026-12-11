"""Regression tests ensuring core features remain intact across changes."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.regression


def test_task_lifecycle_and_counts_regression(client):
    """Verify counts and lists stay consistent across create, edit, toggle, and delete."""
    t1 = client.post("/api/tasks", json={"title": "Task One", "priority": "low"}).get_json()["task"]
    t2 = client.post("/api/tasks", json={"title": "Task Two", "priority": "high"}).get_json()["task"]

    res = client.get("/api/tasks").get_json()
    assert res["total"] == 2
    assert res["pending"] == 2
    assert res["completed"] == 0

    # Complete Task One and reopen it
    client.put(f"/api/tasks/{t1['id']}", json={"completed": True})
    mid = client.get("/api/tasks").get_json()
    assert mid["pending"] == 1
    assert mid["completed"] == 1

    client.put(f"/api/tasks/{t1['id']}", json={"completed": False})
    reopened = client.get("/api/tasks").get_json()
    assert reopened["pending"] == 2
    assert reopened["completed"] == 0

    # Edit Task Two title only; priority should remain 'high'
    edited = client.put(f"/api/tasks/{t2['id']}", json={"title": "Task Two Revised"}).get_json()["task"]
    assert edited["priority"] == "high"
    assert edited["title"] == "Task Two Revised"

    # Delete Task One and check remaining count
    client.delete(f"/api/tasks/{t1['id']}")
    final = client.get("/api/tasks").get_json()
    assert final["total"] == 1
    assert final["tasks"][0]["id"] == t2["id"]


def test_special_characters_stored_safely(client):
    """Titles with HTML characters are stored verbatim without server error."""
    raw_title = "<script>alert('xss')</script> & DevOps"
    res = client.post("/api/tasks", json={"title": raw_title})
    assert res.status_code == 201
    created = res.get_json()["task"]
    assert created["title"] == raw_title
