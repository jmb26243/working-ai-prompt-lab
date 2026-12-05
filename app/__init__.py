
import os

from flask import Flask, render_template, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    current_user,
    logout_user
)

db = SQLAlchemy()
login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return db.session.get(User, int(user_id))


def create_app(test_config=None):
    app = Flask(__name__)

    # Secret key: use Render's environment variable in production.
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-key-change-later"
    )

    # Database: use PostgreSQL on Render and SQLite locally.
    database_url = os.environ.get(
        "DATABASE_URL", "sqlite:///prompt_lab.db"
    )

    # Configure PostgreSQL to use Psycopg 3.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Apply test settings before initializing extensions.
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # Check that the user's session has not expired due to a
    # password change on another browser.
    @app.before_request
    def validate_session_version():
        if current_user.is_authenticated:
            stored_version = session.get("session_version")

            if stored_version != current_user.session_version:
                logout_user()
                session.pop("session_version", None)

    # Register application blueprints.
    from app.auth import auth
    app.register_blueprint(auth)

    from app.experiments import experiments
    app.register_blueprint(experiments)

    # Create database tables on Render.
    # Import models first so SQLAlchemy knows which tables to create.
    if os.environ.get("RENDER"):
        with app.app_context():
            from app import models
            db.create_all()

    @app.route("/")
    def home():
        return render_template("index.html")

    return app
