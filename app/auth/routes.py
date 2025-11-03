# from flask import render_template, request, jsonify, redirect, url_for, flash
# from app.auth import auth_bp
# import bcrypt
# import pymysql
# from flask_jwt_extended import create_access_token, set_access_cookies, unset_jwt_cookies
# from datetime import timedelta
# import re
# from ..config import create_db_connection

# def validate_email(email):
#     pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
#     return re.match(pattern, email) is not None

# def validate_password(password):
#     return len(password) >= 6

# @auth_bp.route('/register', methods=['GET', 'POST'])
# def register(): 
#     if request.method == 'POST':
#         name = request.form.get('name', '').strip()
#         email = request.form.get('email', '').strip().lower()
#         username = request.form.get('username', '').strip()
#         password = request.form.get('password', '')
#         gender = request.form.get('gender', 'other')
        
#         # Validation
#         if not all([name, email, username, password]):
#             return jsonify({'error': 'All fields are required'}), 400
        
#         if not validate_email(email):
#             return jsonify({'error': 'Invalid email format'}), 400
        
#         if not validate_password(password):
#             return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
#         if gender not in ['male', 'female', 'other']:
#             gender = 'other'
        
#         # Default avatars
#         avatar_map = {
#             'male': '/static/images/avatars/male.png',
#             'female': '/static/images/avatars/female.png',
#             'other': '/static/images/avatars/other.png'
#         }
#         avatar = avatar_map[gender]
        
#         try:
#             connection = create_db_connection()
#             with connection.cursor() as cursor:
#                 # Check if email or username exists
#                 cursor.execute(
#                     "SELECT id FROM users WHERE email = %s OR username = %s",
#                     (email, username)
#                 )
#                 if cursor.fetchone():
#                     return jsonify({'error': 'Email or username already exists'}), 400
                
#                 # Hash password
#                 hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
#                 # Insert user
#                 cursor.execute(
#                     """INSERT INTO users (name, email, username, password_hash, gender, avatar, points)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s)""",
#                     (name, email, username, hashed_password, gender, avatar, 0)
#                 )
#                 connection.commit()
                
#                 # Create JWT token
#                 user_id = cursor.lastrowid
#                 access_token = create_access_token(
#                     identity=user_id,
#                     expires_delta=timedelta(hours=24)
#                 )
                
#                 response = jsonify({
#                     'message': 'Registration successful',
#                     'redirect': url_for('dashboard.index')
#                 })
#                 set_access_cookies(response, access_token)
#                 return response
                
#         except pymysql.Error as e:
#             return jsonify({'error': 'Database error occurred'}), 500
#         finally:
#             connection.close()
    
#     return render_template('auth/register.html')

# @auth_bp.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username = request.form.get('username', '').strip()
#         password = request.form.get('password', '')
        
#         if not username or not password:
#             return jsonify({'error': 'Username and password are required'}), 400
        
#         try:
#             connection = create_db_connection()
#             with connection.cursor() as cursor:
#                 cursor.execute(
#                     "SELECT id, username, password_hash FROM users WHERE username = %s OR email = %s",
#                     (username, username)
#                 )
#                 user = cursor.fetchone()
                
#                 if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
#                     access_token = create_access_token(
#                         identity=user['id'],
#                         expires_delta=timedelta(hours=24)
#                     )
                    
#                     response = jsonify({
#                         'message': 'Login successful',
#                         'redirect': url_for('dashboard.index')
#                     })
#                     set_access_cookies(response, access_token)
#                     return response
#                 else:
#                     return jsonify({'error': 'Invalid credentials'}), 401
                    
#         except pymysql.Error:
#             return jsonify({'error': 'Database error occurred'}), 500
#         finally:
#             connection.close()
    
#     return render_template('auth/login.html')

# @auth_bp.route('/logout', methods=['POST'])
# def logout():
#     response = jsonify({'message': 'Logout successful'})
#     unset_jwt_cookies(response)
#     return response
from flask import request, jsonify, render_template, url_for, make_response
from flask_jwt_extended import create_access_token, unset_jwt_cookies, set_access_cookies
from app.auth import auth_bp
from app.config import create_db_connection, PasswordValidator
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
from pymysql.cursors import DictCursor
import pymysql
import bcrypt

# GET registration form
@auth_bp.route('/register', methods=['GET'])
def register_form():
    return render_template('auth/register.html')

# POST registration
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.form if request.form else request.get_json(force=True) or {}
    name = data.get('name','').strip()
    email = data.get('email','').strip().lower()
    username = data.get('username','').strip()
    password = PasswordValidator.sanitize(data.get('password',''))
    gender = data.get('gender','other')

    if not all([name,email,username,password]):
        return jsonify({'error':'All fields required'}),400

    valid,msg = PasswordValidator.validate(password)
    if not valid: return jsonify({'error': msg}),400

    # Hash the password
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    conn = create_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE username=%s OR email=%s",(username,email))
            if cursor.fetchone():
                return jsonify({'error':'User exists'}),400

            cursor.execute(
                "INSERT INTO users (name,email,username,password_hash,gender) VALUES (%s,%s,%s,%s,%s)",
                (name,email,username,hashed_password,gender)
            )
        conn.commit()
        token = create_access_token(identity=username, expires_delta=timedelta(hours=24))
        return jsonify({'message':'Registration successful','access_token':token,'redirect':'/login'}),201
    finally:
        conn.close()

# GET login form
@auth_bp.route('/login', methods=['GET'])
def login_form():
    return render_template('auth/login.html')

# POST login
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.form if request.form else request.get_json(force=True) or {}
    username = data.get('username','').strip()
    password = PasswordValidator.sanitize(data.get('password',''))

    if not username or not password:
        return jsonify({'error':'Username & password required'}),400

    conn = create_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id,password_hash FROM users WHERE username=%s",(username,))
            user = cursor.fetchone()
            if not user:
                return jsonify({'error':'Invalid credentials'}),401

            stored_hash = user['password_hash']
            try:
                if not bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
                    return jsonify({'error':'Invalid credentials'}),401
            except ValueError:
                # If old plain text password, optionally migrate it to bcrypt
                return jsonify({'error':'Password format invalid. Please reset password.'}),401

            token = create_access_token(identity=str(user['id']), expires_delta=timedelta(hours=1))
            resp = jsonify({
                'message': 'Login successful',
                'redirect': '/dashboard'
            })
            set_access_cookies(resp, token)
            return resp, 200
    finally:
        conn.close()

@auth_bp.route('/logout', methods=['POST'])
def logout():
    resp = jsonify({'msg': 'Logout successful', 'redirect': url_for('auth.login')})
    unset_jwt_cookies(resp)
    return resp, 200
