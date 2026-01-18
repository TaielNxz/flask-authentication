from flask import Blueprint, request, redirect, url_for, render_template, flash, session
from flask_mail import Message

from app.models.User import User
from app.utils.db import db
from app.utils.mail import (
    generate_reset_email_body,
    generate_reset_token,
    verify_reset_token,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
def home():
    users = User.query.all()
    return render_template("index.html", users=users)


# ============================================================================================================== #
# Registration Routes
# ============================================================================================================== #


@auth_bp.route("/register", methods=["GET"])
def register_form():
    return render_template("auth-forms/register.html")


@auth_bp.route("/register", methods=["POST"])
def register_submit():
    # Retrieve form data
    fullname = request.form.get("fullname", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    # Check for missing fields
    if not fullname or not email or not password:
        flash("All fields are required", "error")
        return redirect(url_for("auth.register_form"))

    # Check if email already exists
    if User.query.filter_by(email=email).first():
        flash("Email already registered", "error")
        return redirect(url_for("auth.register_form"))

    # Create new user and Add to database
    try:
        new_user = User(fullname=fullname, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("User created successfully", "success")

    # Or rollback on error
    except Exception as e:
        db.session.rollback()
        flash(f"Error creating user: {str(e)}", "error")

    return redirect(url_for("auth.home"))


# ============================================================================================================== #
# Login & Logout Routes
# ============================================================================================================== #


@auth_bp.route("/login", methods=["GET"])
def login_form():
    return render_template("auth-forms/login.html")


@auth_bp.route("/login", methods=["POST"])
def login_submit():
    # Retrieve form data
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    # Fetch user by email
    user = User.query.filter_by(email=email).first()

    # Validate credentials
    if not user or not user.check_password(password):
        flash("Invalid credentials", "error")
        return redirect(url_for("auth.login_form"))

    flash("Logged in successfully", "success")

    # Store user ID in session
    session["user_id"] = user.id

    return redirect(url_for("profile.private_profile"))


@auth_bp.route("/login/2fa", methods=["GET"])
def login_2fa_submit():
    # Placeholder for 2FA login logic
    flash("2fa login is not implemented yet.", "info")
    return redirect(url_for("auth.login_form"))


@auth_bp.route("/login/google", methods=["GET"])
def login_google_submit():
    # Placeholder for Google OAuth login logic
    flash("Google login is not implemented yet.", "info")
    return redirect(url_for("auth.login_form"))


@auth_bp.route("/login/github", methods=["GET"])
def login_github_submit():
    # Placeholder for GitHub OAuth login logic
    flash("GitHub login is not implemented yet.", "info")
    return redirect(url_for("auth.login_form"))


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    flash("Logged out successfully", "success")
    return redirect(url_for("auth.home"))


# ============================================================================================================== #
# Password Reset Routes
# ============================================================================================================== #


@auth_bp.route("/forgot-password", methods=["GET"])
def forgot_password_form():
    return render_template("auth-forms/forgot_password.html")


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password_submit():
    from app import mail

    # Retrieve email from form
    email = request.form.get("email", "").strip()
    if not email:
        flash("Email is required", "error")
        return redirect(url_for("auth.forgot_password_form"))

    # Check if user exists
    user = User.query.filter_by(email=email).first()

    # If user exists, generate reset token and send email
    if user:
        token = generate_reset_token(user.email)
        reset_link = url_for("auth.reset_password_form", token=token, _external=True)
        msg = Message(
            subject="Password Reset Request",
            recipients=[email],
            body=generate_reset_email_body(reset_link),
        )
        mail.send(msg)

    # Always show success message
    flash("If that email exists, a password reset link has been sent.", "success")

    return redirect(url_for("auth.login_form"))


@auth_bp.route("/reset-password/<token>", methods=["GET"])
def reset_password_form(token):
    # Check if token is valid
    email = verify_reset_token(token)
    if not email:
        flash("Invalid or expired reset link", "error")
        return redirect(url_for("auth.login_form"))

    # Render reset password form
    return render_template("auth-forms/reset_password.html", token=token)


@auth_bp.route("/reset-password/<token>", methods=["POST"])
def reset_password_submit(token):
    # Check if token is valid
    email = verify_reset_token(token)
    if not email:
        flash("Invalid or expired reset link", "error")
        return redirect(url_for("auth.login_form"))

    # Retrieve new password from form
    new_password = request.form.get("new_password")
    confirm_password = request.form.get("confirm_password")

    # Check for missing password
    if not new_password or not confirm_password:
        flash("Both password fields are required", "error")
        return redirect(request.url)

    # Check if passwords match
    if new_password != confirm_password:
        flash("Passwords do not match", "error")
        return redirect(request.url)

    # Update user's password
    user = User.query.filter_by(email=email).first()
    user.set_password(new_password)  # type: ignore
    db.session.commit()

    flash("Password reset successful. You can now log in.", "success")
    return redirect(url_for("auth.login_form"))
