"""Locust load testing script for the To-Do List API."""

from __future__ import annotations

import uuid

from locust import HttpUser, between, task


class TodoAppUser(HttpUser):
    """Simulates user traffic across homepage, task listing, creation, and cleanup."""

    wait_time = between(0.5, 1.5)

    @task(2)
    def view_homepage_and_tasks(self):
        """Load homepage and fetch all tasks."""
        self.client.get("/")
        self.client.get("/api/tasks")

    @task(1)
    def create_complete_and_delete_task(self):
        """Perform a full task lifecycle via the REST API."""
        title = f"LoadTest-{uuid.uuid4().hex[:8]}"
        create_res = self.client.post(
            "/api/tasks",
            json={"title": title, "description": "Locust run", "priority": "medium"},
        )
        if create_res.status_code == 201:
            task_id = create_res.json()["task"]["id"]
            self.client.put(f"/api/tasks/{task_id}", json={"completed": True})
            self.client.delete(f"/api/tasks/{task_id}")
