# import os
# import urllib.parse
# from dotenv import load_dotenv
# import pymysql.cursors  # ✅ Import cursor classes

# # Load environment variables
# load_dotenv()

# class Config:
#     """Base configuration class with common settings"""
    
#     # Flask Configuration
#     SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
#     FLASK_ENV = os.getenv('FLASK_ENV', 'development')
#     DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
    
#     # JWT Configuration
#     JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
#     JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600))
#     JWT_TOKEN_LOCATION = ['cookies']
#     JWT_COOKIE_SECURE = os.getenv('FLASK_ENV') == 'production'
#     JWT_COOKIE_CSRF_PROTECT = True
#     JWT_CSRF_CHECK_FORM = True
    
#     # Static configuration
#     STATIC_FOLDER = 'static'
#     TEMPLATES_FOLDER = 'templates'
    
#     # Upload configuration
#     MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
#     @staticmethod
#     def parse_db_password(password):
#         """
#         Properly handle special characters in database passwords
#         using URL encoding for connection strings
#         """
#         if not password:
#             return ''
        
#         # For direct parameter passing (PyMySQL), we don't need to encode
#         # But we'll handle special characters that might cause issues
#         try:
#             # Return as-is for parameterized queries (safe)
#             return str(password)
#         except Exception as e:
#             raise ValueError(f"Invalid password format: {str(e)}")
    
#     @staticmethod
#     def get_mysql_connection_params():
#         """Get MySQL connection parameters with proper password handling"""
#         password = os.getenv('MYSQL_PASSWORD', '')
        
#         try:
#             parsed_password = Config.parse_db_password(password)
#         except ValueError as e:
#             raise ValueError(f"Database password configuration error: {str(e)}")
        
#         return {
#             'host': os.getenv('MYSQL_HOST', 'localhost'),
#             'user': os.getenv('MYSQL_USER', 'taskuser'),
#             'password': parsed_password,
#             'database': os.getenv('MYSQL_DB', 'taskmanager'),
#             'port': int(os.getenv('MYSQL_PORT', 3306)),
#             'charset': 'utf8mb4',
#             'cursorclass': pymysql.cursors.DictCursor
#         }
    
#     @staticmethod
#     def get_mysql_connection_string():
#         """Get MySQL connection string with proper password encoding"""
#         host = os.getenv('MYSQL_HOST', 'localhost')
#         user = os.getenv('MYSQL_USER', 'taskuser')
#         password = os.getenv('MYSQL_PASSWORD', '')
#         database = os.getenv('MYSQL_DB', 'taskmanager')
#         port = os.getenv('MYSQL_PORT', '3306')
        
#         # URL encode the password for connection strings
#         encoded_password = urllib.parse.quote_plus(password)
        
#         return f"mysql+pymysql://{user}:{encoded_password}@{host}:{port}/{database}"


# class DevelopmentConfig(Config):
#     """Development configuration"""
    
#     DEBUG = True
#     TESTING = False
    
#     # Development-specific database settings
#     MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
#     MYSQL_USER = os.getenv('MYSQL_USER', 'taskuser')
#     MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'taskpassword')
#     MYSQL_DB = os.getenv('MYSQL_DB', 'taskmanager_dev')
#     MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    
#     # Development JWT settings
#     JWT_COOKIE_SECURE = False  # Allow HTTP in development


# class ProductionConfig(Config):
#     """Production configuration"""
    
#     DEBUG = False
#     TESTING = False
    
#     # Production-specific database settings
#     MYSQL_HOST = os.getenv('MYSQL_HOST', 'db')
#     MYSQL_USER = os.getenv('MYSQL_USER', 'taskuser')
#     MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
#     MYSQL_DB = os.getenv('MYSQL_DB', 'taskmanager')
#     MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    
#     # Production security settings
#     JWT_COOKIE_SECURE = True
#     JWT_COOKIE_SAMESITE = 'Lax'
    
#     # Production database connection pool settings
#     DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 5))
#     DB_MAX_OVERFLOW = int(os.getenv('DB_MAX_OVERFLOW', 10))
#     DB_POOL_RECYCLE = int(os.getenv('DB_POOL_RECYCLE', 3600))


# class TestingConfig(Config):
#     """Testing configuration"""
    
#     DEBUG = True
#     TESTING = True
    
#     # Test database
#     MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
#     MYSQL_USER = os.getenv('MYSQL_USER', 'test_user')
#     MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'test_password')
#     MYSQL_DB = os.getenv('MYSQL_DB', 'taskmanager_test')
#     MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    
#     # Test JWT settings
#     JWT_COOKIE_SECURE = False


# class DockerConfig(Config):
#     """Docker-specific configuration"""
    
#     DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
    
#     # Docker database settings
#     MYSQL_HOST = os.getenv('MYSQL_HOST', 'db')
#     MYSQL_USER = os.getenv('MYSQL_USER', 'taskuser')
#     MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'taskpassword')
#     MYSQL_DB = os.getenv('MYSQL_DB', 'taskmanager')
#     MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    
#     # Docker-specific settings
#     JWT_COOKIE_SECURE = False  # Can be HTTP in Docker internal network


# def get_config():
#     """Get appropriate configuration based on environment"""
#     env = os.getenv('FLASK_ENV', 'development')
    
#     config_mapping = {
#         'development': DevelopmentConfig,
#         'production': ProductionConfig,
#         'testing': TestingConfig,
#         'docker': DockerConfig
#     }
    
#     # Also check for DOCKER_ENV for Docker-specific config
#     if os.getenv('DOCKER_ENV') == '1':
#         return DockerConfig()
    
#     return config_mapping.get(env, DevelopmentConfig)()


# # Global configuration instance
# config = get_config()


# def validate_config():
#     """Validate critical configuration settings"""
#     errors = []
    
#     # Check required settings
#     if not config.SECRET_KEY or config.SECRET_KEY.startswith('dev-secret-key'):
#         errors.append("SECRET_KEY must be set and should not use default value")
    
#     if not config.JWT_SECRET_KEY or config.JWT_SECRET_KEY.startswith('jwt-secret-key'):
#         errors.append("JWT_SECRET_KEY must be set and should not use default value")
    
#     # Check database configuration
#     try:
#         db_params = config.get_mysql_connection_params()
#         if not db_params['password']:
#             errors.append("MYSQL_PASSWORD must be set")
#     except ValueError as e:
#         errors.append(str(e))
    
#     if errors:
#         raise ValueError(f"Configuration errors: {', '.join(errors)}")


# def setup_app_config(app):
#     """Setup Flask app configuration"""
    
#     # Set basic Flask config
#     app.config['SECRET_KEY'] = config.SECRET_KEY
#     app.config['DEBUG'] = config.DEBUG
#     app.config['TESTING'] = config.TESTING
    
#     # JWT Configuration
#     app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
#     app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config.JWT_ACCESS_TOKEN_EXPIRES
#     app.config['JWT_TOKEN_LOCATION'] = config.JWT_TOKEN_LOCATION
#     app.config['JWT_COOKIE_SECURE'] = config.JWT_COOKIE_SECURE
#     app.config['JWT_COOKIE_CSRF_PROTECT'] = config.JWT_COOKIE_CSRF_PROTECT
#     app.config['JWT_CSRF_CHECK_FORM'] = config.JWT_CSRF_CHECK_FORM
    
#     # Database configuration
#     app.config['MYSQL_CONFIG'] = config.get_mysql_connection_params()
    
#     # Static files
#     app.config['STATIC_FOLDER'] = config.STATIC_FOLDER
#     app.config['TEMPLATES_FOLDER'] = config.TEMPLATES_FOLDER
    
#     # Security headers (for production)
#     if config.FLASK_ENV == 'production':
#         app.config['SESSION_COOKIE_HTTPONLY'] = True
#         app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
#         app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour
    
#     return app


# # Password complexity validation
# class PasswordValidator:
#     """Validate password strength and handle special characters"""
    
#     @staticmethod
#     def validate_password_complexity(password):
#         """
#         Validate password meets complexity requirements
#         Returns: (is_valid, error_message)
#         """
#         if len(password) < 8:
#             return False, "Password must be at least 8 characters long"
        
#         # Check for at least one uppercase letter
#         if not any(c.isupper() for c in password):
#             return False, "Password must contain at least one uppercase letter"
        
#         # Check for at least one lowercase letter
#         if not any(c.islower() for c in password):
#             return False, "Password must contain at least one lowercase letter"
        
#         # Check for at least one digit
#         if not any(c.isdigit() for c in password):
#             return False, "Password must contain at least one digit"
        
#         # Check for at least one special character
#         special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
#         if not any(c in special_chars for c in password):
#             return False, "Password must contain at least one special character"
        
#         return True, "Password is strong"
    
#     @staticmethod
#     def sanitize_password_input(password):
#         """Sanitize password input to prevent injection attacks"""
#         if not password:
#             return ""
        
#         # Remove any null bytes and excessive whitespace
#         sanitized = password.replace('\0', '').strip()
        
#         # Limit password length (reasonable maximum)
#         if len(sanitized) > 128:
#             sanitized = sanitized[:128]
        
#         return sanitized
    
#     @staticmethod
#     def handle_special_characters_in_auth(password, username):
#         """
#         Handle special characters in authentication context
#         Returns: (processed_password, warnings)
#         """
#         warnings = []
        
#         # Check for problematic character sequences
#         problematic_sequences = ['--', ';', '/*', '*/', "'", '"', '`']
#         for seq in problematic_sequences:
#             if seq in password:
#                 warnings.append(f"Password contains potentially problematic sequence: {seq}")
        
#         # Check if password contains username
#         if username and username.lower() in password.lower():
#             warnings.append("Password should not contain your username")
        
#         return password, warnings


# # Database connection helper with special character handling
# def create_db_connection(app_config=None):
#     """
#     Create database connection with proper error handling for special characters
#     """

    
#     if app_config is None:
#         app_config = config
    
#     try:
#         connection_params = app_config.get_mysql_connection_params()
        
#         # Test connection with special character handling
#         connection = pymysql.connect(**connection_params)
        
#         return connection
        
#     except pymysql.Error as e:
#         error_code, error_msg = e.args
#         if error_code == 1045:  # Access denied
#             raise ConnectionError(
#                 f"Database access denied. Please check username and password. "
#                 f"Special characters in password may need to be properly escaped. "
#                 f"Original error: {error_msg}"
#             )
#         elif error_code == 2003:  # Can't connect to server
#             raise ConnectionError(f"Cannot connect to database server: {error_msg}")
#         else:
#             raise ConnectionError(f"Database connection error: {error_msg}")


# # Environment-specific configuration examples
# def print_config_summary():
#     """Print a summary of the current configuration (for debugging)"""
#     print("=== Configuration Summary ===")
#     print(f"Environment: {config.FLASK_ENV}")
#     print(f"Debug Mode: {config.DEBUG}")
#     print(f"Database Host: {config.get_mysql_connection_params()['host']}")
#     print(f"Database User: {config.get_mysql_connection_params()['user']}")
#     print(f"Database: {config.get_mysql_connection_params()['database']}")
#     print("=============================")


# if __name__ == '__main__':
#     # Test configuration
#     try:
#         validate_config()
#         print("✓ Configuration is valid")
#         print_config_summary()
#     except ValueError as e:
#         print(f"✗ Configuration error: {e}")

import os
import urllib.parse
from dotenv import load_dotenv
import pymysql.cursors

# Load environment
load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'

    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600))
    JWT_TOKEN_LOCATION = ['cookies']
    JWT_COOKIE_SECURE = os.getenv('FLASK_ENV') == 'production'
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_CSRF_CHECK_FORM = True
    SESSION_COOKIE_HTTPONLY = False
    STATIC_FOLDER = 'static'
    TEMPLATES_FOLDER = 'templates'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    @staticmethod
    def get_mysql_connection_params():
        password = os.getenv('MYSQL_PASSWORD', '')
        return {
            'host': os.getenv('MYSQL_HOST', 'localhost'),
            'user': os.getenv('MYSQL_USER', 'taskuser'),
            'password': password,
            'database': os.getenv('MYSQL_DB', 'taskmanager'),
            'port': int(os.getenv('MYSQL_PORT', 3306)),
            'charset': 'utf8mb4',
            'cursorclass': pymysql.cursors.DictCursor
        }

config = Config()

def setup_app_config(app):
    app.config['SECRET_KEY'] = config.SECRET_KEY
    app.config['DEBUG'] = config.DEBUG
    app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config.JWT_ACCESS_TOKEN_EXPIRES
    app.config['JWT_TOKEN_LOCATION'] = config.JWT_TOKEN_LOCATION
    app.config['JWT_COOKIE_SECURE'] = config.JWT_COOKIE_SECURE
    app.config['JWT_COOKIE_CSRF_PROTECT'] = config.JWT_COOKIE_CSRF_PROTECT
    app.config['JWT_CSRF_CHECK_FORM'] = config.JWT_CSRF_CHECK_FORM
    app.config['MYSQL_CONFIG'] = config.get_mysql_connection_params()
    app.config['STATIC_FOLDER'] = config.STATIC_FOLDER
    app.config['TEMPLATES_FOLDER'] = config.TEMPLATES_FOLDER
    return app

def create_db_connection(cursor_class=None, app_config=None):
    if app_config is None:
        app_config = config

    # Get the base connection params
    params = app_config.get_mysql_connection_params()

    # Override cursor class only if passed explicitly
    if cursor_class:
        params['cursorclass'] = cursor_class

    try:
        return pymysql.connect(**params)
    except pymysql.MySQLError as e:
        code, msg = e.args if len(e.args) == 2 else ('UNKNOWN', str(e))
        raise ConnectionError(f"Database connection failed [{code}]: {msg}")


def validate_config():
    errors = []
    if not config.SECRET_KEY or config.SECRET_KEY.startswith('dev-secret-key'):
        errors.append("SECRET_KEY invalid")
    if not config.JWT_SECRET_KEY or config.JWT_SECRET_KEY.startswith('jwt-secret-key'):
        errors.append("JWT_SECRET_KEY invalid")
    db_params = config.get_mysql_connection_params()
    if not db_params['password']:
        errors.append("MYSQL_PASSWORD missing")
    if errors:
        raise ValueError(', '.join(errors))

class PasswordValidator:
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    @staticmethod
    def sanitize(password: str) -> str:
        if not password: return ""
        return password.replace('\0','').strip()[:128]

    @staticmethod
    def validate(password: str):
        if len(password) < 8: return False, "Password min 8 chars"
        if not any(c.isupper() for c in password): return False, "Password needs uppercase"
        if not any(c.islower() for c in password): return False, "Password needs lowercase"
        if not any(c.isdigit() for c in password): return False, "Password needs digit"
        if not any(c in PasswordValidator.special_chars for c in password):
            return False, "Password needs special char"
        return True, "Password strong"
    

