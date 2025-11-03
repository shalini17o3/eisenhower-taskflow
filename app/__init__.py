from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from app.config import setup_app_config, validate_config, create_db_connection

def create_app():
    app = Flask(__name__)

    # --------------------------------
    # ⚙️ Load and Validate Configuration
    # --------------------------------
    setup_app_config(app)

    try:
        validate_config()
    except ValueError as e:
        print(f"Configuration warning: {e}")

    # --------------------------------
    # 🔐 JWT (Cookie-based + CSRF Secure)
    # --------------------------------
    app.config['JWT_TOKEN_LOCATION'] = ['cookies']
    app.config['JWT_ACCESS_COOKIE_PATH'] = '/'
    app.config['JWT_COOKIE_CSRF_PROTECT'] = True
    app.config['JWT_COOKIE_SECURE'] = False           # True in production (HTTPS)
    app.config['JWT_COOKIE_SAMESITE'] = 'Lax'
    app.config['JWT_ACCESS_COOKIE_NAME'] = 'access_token_cookie'
    app.config['JWT_CSRF_IN_COOKIES'] = True
    app.config['JWT_CSRF_CHECK_FORM'] = False          # We'll use headers, not forms

    # --------------------------------
    # 🌍 Enable CORS for Frontend Access
    # --------------------------------
    CORS(app, supports_credentials=True)

    # --------------------------------
    # 🔧 Initialize JWT
    # --------------------------------
    jwt = JWTManager(app)

    # --------------------------------
    # 🗄️ Database Helper Attachment
    # --------------------------------
    app.get_db_connection = create_db_connection

    # --------------------------------
    # 📦 Register Blueprints
    # --------------------------------
    from app.auth import auth_bp
    from app.dashboard import dashboard_bp
    from app.tasks import tasks_bp
    from app.profile import profile_bp
    from app.matrix import matrix_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(matrix_bp)

    # --------------------------------
    # ⚠️ Error Handlers
    # --------------------------------
    @app.errorhandler(404)
    def not_found(error):
        return {"error": "Resource not found"}, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "Internal server error"}, 500

    # --------------------------------
    # ✅ Root Route (Optional)
    # --------------------------------
    @app.route('/')
    def home():
        return {"message": "Welcome to TaskFlow API 🚀"}

    return app
