# File: app/dashboard/routes.py
from flask import render_template, jsonify
from app.dashboard import dashboard_bp
from flask_jwt_extended import jwt_required, get_jwt_identity
import pymysql
from app.config import create_db_connection

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@jwt_required()
def index():
    user_id = int(get_jwt_identity())
    conn = None

    try:
        conn = create_db_connection()
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 🧠 Get user info
            cursor.execute("""
                SELECT id, name, username, avatar, points 
                FROM users 
                WHERE id = %s
            """, (user_id,))
            user = cursor.fetchone() or {}

            # 📊 Get task statistics
            cursor.execute("""
                SELECT 
                    COUNT(*) AS total_tasks,
                    SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) AS completed_tasks,
                    SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) AS pending_tasks,
                    SUM(CASE WHEN urgency = 'critical' AND completed = 0 THEN 1 ELSE 0 END) AS critical_tasks
                FROM tasks
                WHERE user_id = %s
            """, (user_id,))
            stats = cursor.fetchone() or {
                'total_tasks': 0,
                'completed_tasks': 0,
                'pending_tasks': 0,
                'critical_tasks': 0
            }

            # 🕒 Recent tasks
            cursor.execute("""
                SELECT id, title, description, urgency, importance, completed, due_date, reward
                FROM tasks
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT 5
            """, (user_id,))
            recent_tasks = cursor.fetchall() or []

            # 💰 Total rewards earned (for completed tasks)
            cursor.execute("""
                SELECT COALESCE(SUM(reward), 0) AS total_rewards
                FROM tasks
                WHERE user_id = %s AND completed = 1
            """, (user_id,))
            total_rewards = cursor.fetchone().get('total_rewards', 0)

    except pymysql.Error as e:
        print(f"Database error: {e}")
        return jsonify({'error': 'Database error occurred'}), 500
    finally:
        if conn:
            conn.close()

    return render_template(
        'dashboard/index.html',
        user=user,
        stats=stats,
        recent_tasks=recent_tasks,
        total_rewards=total_rewards
    )
