from flask import Blueprint
from web.controllers.users import users_bp
from web.controllers.auth import auth_bp
from web.controllers.sectores import bp as sectores_bp
from web.controllers.personal import personal_bp

api_bp = Blueprint("api", __name__, url_prefix="/api")

api_bp.register_blueprint(auth_bp)
api_bp.register_blueprint(users_bp)
api_bp.register_blueprint(sectores_bp)
api_bp.register_blueprint(personal_bp)
