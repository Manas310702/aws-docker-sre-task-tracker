
from flask import Blueprint, jsonify, request
from app.database import get_db_connection

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True)

    if not data or not data.get("title"):
        return jsonify({"error": "Task title is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            INSERT INTO tasks (title, description, completed)
            VALUES (%s, %s, %s)
            """,
            (
                data["title"],
                data.get("description", ""),
                False
            )
        )

        conn.commit()
        task_id = cursor.lastrowid

        cursor.execute(
            "SELECT * FROM tasks WHERE id = %s",
            (task_id,)
        )
        task = cursor.fetchone()

        return jsonify(task), 201

    finally:
        cursor.close()
        conn.close()


@tasks_bp.route("/tasks", methods=["GET"])
def get_tasks():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM tasks ORDER BY id")
        tasks = cursor.fetchall()
        return jsonify(tasks), 200

    finally:
        cursor.close()
        conn.close()


@tasks_bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM tasks WHERE id = %s",
            (task_id,)
        )
        task = cursor.fetchone()

        if task is None:
            return jsonify({"error": "Task not found"}), 404

        return jsonify(task), 200

    finally:
        cursor.close()
        conn.close()


@tasks_bp.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "JSON body is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM tasks WHERE id = %s",
            (task_id,)
        )
        task = cursor.fetchone()

        if task is None:
            return jsonify({"error": "Task not found"}), 404

        allowed_fields = {
            "title", "description", "completed"
        }

        updates = {
            key: value
            for key, value in data.items()
            if key in allowed_fields
        }

        if "completed" in updates and not isinstance(
            updates["completed"], bool
        ):
            return jsonify({
                "error": "completed must be a boolean"
            }), 400

        if "title" in updates and not updates["title"]:
            return jsonify({
                "error": "Task title cannot be empty"
            }), 400

        if updates:
            columns = ", ".join(
                f"{key} = %s" for key in updates
            )
            values = list(updates.values())
            values.append(task_id)

            cursor.execute(
                f"UPDATE tasks SET {columns} WHERE id = %s",
                values
            )
            conn.commit()

        cursor.execute(
            "SELECT * FROM tasks WHERE id = %s",
            (task_id,)
        )
        updated_task = cursor.fetchone()

        return jsonify(updated_task), 200

    finally:
        cursor.close()
        conn.close()


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id FROM tasks WHERE id = %s",
            (task_id,)
        )

        task = cursor.fetchone()

        if task is None:
            return jsonify({"error": "Task not found"}), 404

        cursor.execute(
            "DELETE FROM tasks WHERE id = %s",
            (task_id,)
        )
        conn.commit()

        return jsonify({
            "message": "Task deleted successfully"
        }), 200

    finally:
        cursor.close()
        conn.close()
