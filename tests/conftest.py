"""Shared pytest fixtures for unit, integration, and API tests."""

from __future__ import annotations

import pytest

from app import create_app
from app.models import init_db


@pytest.fixture()
def db_path(tmp_path):
    """Create a temporary SQLite database path for an isolated test."""
    path = str(tmp_path / "test_tasks.db")
    init_db(path)
    return path


@pytest.fixture()
def app(tmp_path):
    """Create a Flask application configured with an isolated test database."""
    test_db = str(tmp_path / "app_test.db")
    flask_app = create_app(
        {
            "TESTING": True,
            "DATABASE": test_db,
        }
    )
    return flask_app


@pytest.fixture()
def client(app):
    """Return a Flask test client."""
    return app.test_client()
