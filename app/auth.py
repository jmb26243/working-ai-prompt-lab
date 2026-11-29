
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("Please complete all fields.")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(username=username).first():
            flash("That username is already taken.")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Your password must be at least 8 characters.")
            return redirect(url_for("auth.register"))

        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully! Please sign in.")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            session["session_version"] = user.session_version

            flash("Welcome back!")
            return redirect(url_for("home"))

        flash("Invalid email or password.")

    return render_template("login.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    session.pop("session_version", None)

    flash("You have been signed out.")
    return redirect(url_for("home"))


@auth.route("/account", methods=["GET", "POST"])
@login_required
def account_settings():
    if request.method == "POST":
        new_username = request.form.get("username", "").strip()

        if not new_username:
            flash("Username cannot be empty.")
            return redirect(url_for("auth.account_settings"))

        existing_user = User.query.filter(
            User.username == new_username,
            User.id != current_user.id
        ).first()

        if existing_user:
            flash("That username is already taken.")
            return redirect(url_for("auth.account_settings"))

        current_user.username = new_username
        db.session.commit()

        flash("Your username has been updated successfully!")
        return redirect(url_for("auth.account_settings"))

    return render_template("account_settings.html")


@auth.route("/account/password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Verify the current password.
        if not current_user.check_password(current_password):
            flash("Your current password is incorrect.")
            return redirect(url_for("auth.change_password"))

        # Check the new password length.
        if len(new_password) < 8:
            flash("Your new password must be at least 8 characters.")
            return redirect(url_for("auth.change_password"))

        # Make sure the passwords match.
        if new_password != confirm_password:
            flash("Your new passwords do not match.")
            return redirect(url_for("auth.change_password"))

        # Save the new password and invalidate older sessions.
        current_user.set_password(new_password)
        current_user.session_version += 1
        db.session.commit()

        # Keep the current browser session valid.
        session["session_version"] = current_user.session_version

        flash("Your password has been changed successfully!")
        return redirect(url_for("auth.account_settings"))

    return render_template("change_password.html")
