from flask import Flask
from config import DATABASE_URI
from app.utils.db import db
from app.routes.auth import auth_bp
from app.routes.profile import profile_bp

import os

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)

    return app