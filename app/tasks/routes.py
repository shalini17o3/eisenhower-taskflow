from flask import render_template, request, jsonify, make_response
from app.tasks import tasks_bp
from flask_jwt_extended import jwt_required, get_jwt_identity
import pymysql
from datetime import datetime
from app.config import create_db_connection

@tasks_bp.route('/')
@jwt_required()
def index():
    user_id = int(get_jwt_identity())
    filter_type = request.args.get('filter', 'all')
    
    try:
        conn = create_db_connection()
        with conn.cursor() as cursor:
            base_query = "SELECT * FROM tasks WHERE user_id = %s"
            params = [user_id]
            
            if filter_type == 'completed':
                query = base_query + " AND completed = 1"
            elif filter_type == 'pending':
                query = base_query + " AND completed = 0"
            elif filter_type == 'critical':
                query = base_query + " AND urgency = 'critical' AND completed = 0"
            else:
                query = base_query
            
            query += " ORDER BY created_at DESC"
            cursor.execute(query, params)
            tasks = cursor.fetchall()
            
    except pymysql.Error:
        return jsonify({'error': 'Database error'}), 500
    finally:
        conn.close()
    
    return render_template('tasks/index.html', tasks=tasks, current_filter=filter_type)

@tasks_bp.route('/create', methods=['POST'])
@jwt_required()
def create_task():
    user_id = int(get_jwt_identity())
    data = request.get_json(force=True)
    
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    urgency = data.get('urgency', 'low')
    importance = data.get('importance', 'low')
    due_date = data.get('due_date')
    reward = data.get('reward', '').strip()
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    # Eisenhower Matrix points
    points_map = {
        ('critical', 'high'): 50, ('critical', 'medium'): 40, ('critical', 'low'): 30,
        ('high', 'high'): 40, ('high', 'medium'): 30, ('high', 'low'): 20,
        ('medium', 'high'): 30, ('medium', 'medium'): 20, ('medium', 'low'): 10,
        ('low', 'high'): 20, ('low', 'medium'): 10, ('low', 'low'): 5
    }
    points = points_map.get((urgency, importance), 10)
    
    try:
        conn = create_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO tasks (user_id, title, description, urgency, importance, due_date, reward, points)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (user_id, title, description, urgency, importance, due_date, reward, points))
            conn.commit()
        return jsonify({'message': 'Task created successfully'}), 201
    except pymysql.Error:
        return jsonify({'error': 'Database error'}), 500
    finally:
        conn.close()
# ✅ COMPLETE Task
@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
@jwt_required()
def complete_task(task_id):
    user_id = int(get_jwt_identity())

    try:
        conn = create_db_connection()
        with conn.cursor() as cursor:
            # Get task points
            cursor.execute("SELECT points FROM tasks WHERE id = %s AND user_id = %s", (task_id, user_id))
            task = cursor.fetchone()

            if not task:
                return jsonify({'error': 'Task not found'}), 404

            # Mark as completed
            cursor.execute("""
                UPDATE tasks 
                SET completed = 1, completed_at = %s 
                WHERE id = %s AND user_id = %s
            """, (datetime.now(), task_id, user_id))

            # Update user points
            cursor.execute("UPDATE users SET points = points + %s WHERE id = %s", (task['points'], user_id))

            conn.commit()
        return jsonify({'message': 'Task completed! Points awarded.'}), 200

    except pymysql.Error:
        return jsonify({'error': 'Database error'}), 500
    finally:
        conn.close()

# ✅ DELETE Task
@tasks_bp.route('/<int:task_id>/delete', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    user_id = int(get_jwt_identity())
    
    try:
        conn = create_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tasks WHERE id = %s AND user_id = %s", (task_id, user_id))
            conn.commit()
            
        return jsonify({'message': 'Task deleted successfully'}), 200
        
    except pymysql.Error:
        return jsonify({'error': 'Database error'}), 500
    finally:
        conn.close()