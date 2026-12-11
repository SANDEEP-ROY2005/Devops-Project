"""Flask application factory for the To-Do List web application."""

from __future__ import annotations

import os
from typing import Any

from flask import Flask

from app.models import init_db


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)

    default_db_path = os.path.abspath(
        os.path.join(app.root_path, "..", "data", "tasks.db")
    )

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or os.urandom(24),
        DATABASE=os.environ.get("DATABASE_PATH", default_db_path),
    )

    if test_config is not None:
        app.config.update(test_config)

    init_db(app.config["DATABASE"])

    from app.routes import bp

    app.register_blueprint(bp)

    return app
