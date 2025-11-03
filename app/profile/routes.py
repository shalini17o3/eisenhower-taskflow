from flask import render_template, request, jsonify
from app.profile import profile_bp
from flask_jwt_extended import jwt_required, get_jwt_identity
import pymysql
import bcrypt
from app.config import create_db_connection

@profile_bp.route('/')
@jwt_required()
def index():
    user_id = int(get_jwt_identity())
    
    try:
        conn = create_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT id, name, email, username, gender, avatar, points, created_at
                FROM users WHERE id = %s
            """, (user_id,))
            user = cursor.fetchone()
            
    except pymysql.Error:
        return jsonify({'error': 'Database error'}), 500
    finally:
        conn.close()
    
    return render_template('profile/index.html', user=user)

@profile_bp.route('/update', methods=['POST'])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')
    
    if not name or not email:
        return jsonify({'error': 'Name and email are required'}), 400
    
    try:
        conn = create_db_connection
        with conn.cursor() as cursor:
            # Check if email is taken by another user
            cursor.execute("SELECT id FROM users WHERE email = %s AND id != %s", (email, user_id))
            if cursor.fetchone():
                return jsonify({'error': 'Email already taken'}), 400
            
            update_fields = ["name = %s", "email = %s"]
            params = [name, email]
            
            # Update password if provided
            if current_password and new_password:
                if len(new_password) < 6:
                    return jsonify({'error': 'New password must be at least 6 characters'}), 400
                
                # Verify current password
                cursor.execute("SELECT password_hash FROM users WHERE id = %s", (user_id,))
                user = cursor.fetchone()
                
                if not bcrypt.checkpw(current_password.encode('utf-8'), user['password_hash'].encode('utf-8')):
                    return jsonify({'error': 'Current password is incorrect'}), 400
                
                hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                update_fields.append("password_hash = %s")
                params.append(hashed_password)
            
            params.append(user_id)
            cursor.execute(
                f"UPDATE users SET {', '.join(update_fields)} WHERE id = %s",
                params
            )
            conn.commit()
            
        return jsonify({'message': 'Profile updated successfully'})
        
    except pymysql.Error:
        return jsonify({'error': 'Database error'}), 500
    finally:
        conn.close()