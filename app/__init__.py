from flask import Flask
from dotenv import load_dotenv
import os
from app.utils.db import db
from flask_mail import Mail
from flask_login import LoginManager
from app.routes.auth import auth_bp
from app.routes.profile import profile_bp

# Initialize extensions
mail = Mail()
login_manager = LoginManager()
load_dotenv()

def create_app():
    # Create Flask application instance
    app = Flask(__name__)

    # Secret key configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    
    # Database configuration
    user = os.getenv('DB_USER')
    password = os.getenv('DB_PASSWORD')
    host = os.getenv('DB_HOST')
    port = os.getenv('DB_PORT')
    database = os.getenv('DB_DATABASE_NAME')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{user}:{password}@{host}:{port}/{database}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Email configuration
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')

    # Initialize extensions
    db.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login_form' # type: ignore
    login_manager.login_message = 'Please log in first'
    login_manager.login_message_category = 'error'

    # User loader for flask-login
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.User import User
        return User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)

    return app