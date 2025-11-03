# app/matrix/routes.py
from flask import Blueprint, render_template, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.matrix import matrix_bp
# adapt DB import to match your project
from app.config import create_db_connection
import pymysql
from pymysql.cursors import DictCursor


# ------------------------------
# Page route - renders template
# ------------------------------
@matrix_bp.route('/', methods=['GET'])
@jwt_required()
def index():
    # the template will load tasks via AJAX from /api/matrix/tasks
    return render_template('matrix/index.html')

# ------------------------------
# API: fetch tasks JSON
# ------------------------------
@matrix_bp.route('/tasks', methods=['GET'])
@jwt_required()
def api_tasks():
    """
    Query param: filter=all|today|week|upcoming
    Returns: { tasks: [ ... ] }
    """
    user_id = get_jwt_identity()  # adapt if your identity is user id
    filter_type = request.args.get('filter', 'all')

    # compute date ranges
    today = datetime.utcnow().date()
    week_end = today + timedelta(days=7)

    # basic query - adapt column names to your schema
    q = "SELECT id, title, description, urgency, importance, due_date, completed, points, reward FROM tasks WHERE user_id=%s"
    params = [user_id]

    if filter_type == 'today':
        q += " AND DATE(due_date) = %s"
        params.append(today)
    elif filter_type == 'week':
        q += " AND DATE(due_date) >= %s AND DATE(due_date) <= %s"
        params.extend([today, week_end])
    elif filter_type == 'upcoming':
        q += " AND DATE(due_date) > %s"
        params.append(week_end)
    # else 'all' -> no additional filter

    q += " ORDER BY due_date IS NULL, due_date ASC"

    conn = create_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(q, params)
            rows = cur.fetchall()
            # normalize dates to ISO strings for JS
            for r in rows:
                if r.get('due_date'):
                    r['due_date'] = r['due_date'].isoformat()
            return jsonify({'tasks': rows}), 200
    except Exception as e:
        # log e in your app logger
        return jsonify({'error': 'DB error', 'details': str(e)}), 500
    finally:
        conn.close()

# ------------------------------
# API: move task - update urgency & importance
# ------------------------------
@matrix_bp.route('/tasks/<int:task_id>/move', methods=['POST'])
@jwt_required()
def api_move_task(task_id):
    """
    Body JSON: { urgency: 'high'|'low'|'critical'|..., importance: 'high'|'low' }
    Updates the task urgency & importance to persist quadrant changes.
    """
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    urgency = data.get('urgency')
    importance = data.get('importance')

    if urgency not in ('low', 'medium', 'high', 'critical') or importance not in ('low', 'medium', 'high'):
        return jsonify({'error': 'invalid attrs'}), 400

    conn = create_db_connection()
    try:
        with conn.cursor() as cur:
            # Ensure task belongs to user (security)
            cur.execute("SELECT id FROM tasks WHERE id=%s AND user_id=%s", (task_id, user_id))
            if cur.rowcount == 0:
                return jsonify({'error': 'not found'}), 404

            cur.execute("UPDATE tasks SET urgency=%s, importance=%s WHERE id=%s", (urgency, importance, task_id))
            return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': 'DB error', 'details': str(e)}), 500
    finally:
        conn.close()
