"""HTTP routes and REST API endpoints for the To-Do List application."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, render_template, request

from app.models import (
    TaskValidationError,
    check_db_health,
    create_task,
    delete_task,
    get_all_tasks,
    get_task_by_id,
    update_task,
)

bp = Blueprint("main", __name__)


def _db_path() -> str:
    """Return the configured SQLite database file path."""
    return current_app.config["DATABASE"]


@bp.route("/", methods=["GET"])
def index():
    """Render the main To-Do List web interface."""
    return render_template("index.html")


@bp.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint verifying application and database availability."""
    if check_db_health(_db_path()):
        return jsonify({"status": "healthy", "database": "connected"}), 200
    return jsonify({"status": "unhealthy", "database": "disconnected"}), 503


@bp.route("/api/tasks", methods=["GET"])
def list_tasks():
    """Return all tasks, optionally filtered by status ('pending' or 'completed')."""
    status_filter = request.args.get("status")
    try:
        tasks = get_all_tasks(_db_path(), status=status_filter)
    except TaskValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    all_tasks = tasks if status_filter is None else get_all_tasks(_db_path())
    completed_count = sum(1 for task in all_tasks if task["completed"])
    pending_count = len(all_tasks) - completed_count

    return (
        jsonify(
            {
                "tasks": tasks,
                "total": len(all_tasks),
                "pending": pending_count,
                "completed": completed_count,
            }
        ),
        200,
    )


@bp.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id: int):
    """Return a single task by ID."""
    task = get_task_by_id(_db_path(), task_id)
    if task is None:
        return jsonify({"error": "Task not found."}), 404
    return jsonify({"task": task}), 200


@bp.route("/api/tasks", methods=["POST"])
def add_task():
    """Create a new task from a JSON request body."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid or missing JSON payload."}), 400

    try:
        task = create_task(
            _db_path(),
            title=payload.get("title"),
            description=payload.get("description", ""),
            priority=payload.get("priority", "medium"),
        )
    except TaskValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"message": "Task created successfully.", "task": task}), 201


@bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
def edit_task(task_id: int):
    """Update an existing task's title, description, priority, or completion status."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not payload:
        return jsonify({"error": "Invalid or empty JSON payload."}), 400

    allowed_keys = {"title", "description", "priority", "completed"}
    if not any(key in payload for key in allowed_keys):
        return jsonify({"error": "No valid fields provided for update."}), 400

    try:
        updated = update_task(
            _db_path(),
            task_id,
            title=payload.get("title") if "title" in payload else None,
            description=payload.get("description") if "description" in payload else None,
            priority=payload.get("priority") if "priority" in payload else None,
            completed=payload.get("completed") if "completed" in payload else None,
        )
    except TaskValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    if updated is None:
        return jsonify({"error": "Task not found."}), 404

    return jsonify({"message": "Task updated successfully.", "task": updated}), 200


@bp.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def remove_task(task_id: int):
    """Delete an existing task by ID."""
    deleted = delete_task(_db_path(), task_id)
    if not deleted:
        return jsonify({"error": "Task not found."}), 404

    return jsonify({"message": "Task deleted successfully.", "id": task_id}), 200
