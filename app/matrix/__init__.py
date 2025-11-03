from flask import Blueprint

matrix_bp = Blueprint('matrix', __name__, url_prefix='/matrix')

from app.matrix import routes