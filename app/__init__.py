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

    app.config["SECRET_KEY"] = "dev-key-change-later"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///prompt_lab.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Apply test settings BEFORE initializing extensions.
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

    from app.auth import auth
    app.register_blueprint(auth)

    from app.experiments import experiments
    app.register_blueprint(experiments)

    @app.route("/")
    def home():
        return render_template("index.html")

    return app
