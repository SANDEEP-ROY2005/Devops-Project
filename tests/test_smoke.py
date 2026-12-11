"""Smoke tests verifying application startup, homepage, API, and database access."""

from __future__ import annotations

import os

import pytest
import requests

pytestmark = pytest.mark.smoke


def test_smoke_app_health_homepage_api_and_db(client):
    """Run smoke checks either against APP_URL (deployed) or local Flask test client."""
    app_url = os.environ.get("APP_URL")

    if app_url:
        base = app_url.rstrip("/")

        health = requests.get(f"{base}/health", timeout=5)
        assert health.status_code == 200
        assert health.json()["status"] == "healthy"
        assert health.json()["database"] == "connected"

        home = requests.get(f"{base}/", timeout=5)
        assert home.status_code == 200
        assert "TaskFlow" in home.text

        created = requests.post(
            f"{base}/api/tasks",
            json={"title": "Smoke Test Task", "priority": "low"},
            timeout=5,
        )
        assert created.status_code == 201
        task_id = created.json()["task"]["id"]

        listed = requests.get(f"{base}/api/tasks", timeout=5)
        assert listed.status_code == 200
        assert any(t["id"] == task_id for t in listed.json()["tasks"])

        deleted = requests.delete(f"{base}/api/tasks/{task_id}", timeout=5)
        assert deleted.status_code == 200
    else:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.get_json() == {"status": "healthy", "database": "connected"}

        home = client.get("/")
        assert home.status_code == 200
        assert b"TaskFlow" in home.data

        created = client.post("/api/tasks", json={"title": "Smoke Test Task"})
        assert created.status_code == 201
        task_id = created.get_json()["task"]["id"]

        listed = client.get("/api/tasks")
        assert listed.status_code == 200
        assert any(t["id"] == task_id for t in listed.get_json()["tasks"])

        deleted = client.delete(f"/api/tasks/{task_id}")
        assert deleted.status_code == 200
