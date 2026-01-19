from flask import Blueprint, request, redirect, url_for, render_template, flash, session
from flask_login import login_user, logout_user, current_user
from flask_mail import Message
from datetime import datetime, timedelta, timezone
import secrets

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
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for("profile.private_profile"))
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
        
        # Auto-login after successful registration
        login_user(new_user, remember=True)
        flash("Account created successfully! Welcome!", "success")
        return redirect(url_for("profile.private_profile"))

    # Or rollback on error
    except Exception as e:
        db.session.rollback()
        flash(f"Error creating user: {str(e)}", "error")
        return redirect(url_for("auth.register_form"))


# ============================================================================================================== #
# Regular Login
# ============================================================================================================== #


@auth_bp.route("/login", methods=["GET"])
def login_form():
    return render_template("auth-forms/login.html")


@auth_bp.route("/login", methods=["POST"])
def login_submit():
    # Retrieve form data
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    user = User.query.filter_by(email=email).first()

    # Validate credentials
    if not user or not user.check_password(password):
        flash("Invalid credentials", "error")
        return redirect(url_for("auth.login_form"))

    # Log user in with flask-login
    login_user(user, remember=True)
    flash("Logged in successfully", "success")
    return redirect(url_for("profile.private_profile"))


# ============================================================================================================== #
# 2FA LOGIN
# ============================================================================================================== #


@auth_bp.route("/login/start-2fa", methods=["POST"])
def initiate_2fa_login():
    """
    Step 1: Validate user credentials and initialize a 2FA session.
    This does NOT log the user in yet.
    """
    # Retrieve credentials from login form
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    # Look up user by email
    user = User.query.filter_by(email=email).first()

    # Validate credentials
    if not user or not user.check_password(password):
        flash("Invalid credentials", "error")
        return redirect(url_for("auth.login_form"))

    user.twofa_enabled = True

    # Ensure user has 2FA enabled
    if not getattr(user, "twofa_enabled", False):
        flash("2FA is not enabled for this account", "error")
        return redirect(url_for("auth.login_form"))

    # Store temporary 2FA state (user is NOT logged in yet)
    session["2fa_user_id"] = user.id
    session["2fa_method"] = "email"

    # Redirect to 2FA method selection page
    return redirect(url_for("auth.show_2fa_methods"))


@auth_bp.route("/login/2fa", methods=["GET"])
def show_2fa_methods():
    """
    Step 2: Show available 2FA methods.
    Currently only email-based 2FA is supported.
    """
    return render_template("auth-forms/login_2fa.html")


@auth_bp.route("/login/2fa/verify", methods=["GET"])
def show_2fa_verification_form():
    """
    Step 3: Render the form where the user enters the 2FA code.
    """
    if not session.get("2fa_user_id"):
        return redirect(url_for("auth.login_form"))
    return render_template("auth-forms/2fa.html")


@auth_bp.route("/login/2fa/email/send", methods=["POST"])
def send_2fa_email_code():
    """
    Step 3.5: Generate and email a 2FA verification code.
    """
    from app import mail

    # Ensure valid 2FA session
    user_id = session.get("2fa_user_id")
    if not user_id:
        return redirect(url_for("auth.login_form"))

    user = User.query.get(user_id)
    if not user:
        flash("Invalid 2FA session", "error")
        return redirect(url_for("auth.login_form"))

    # Generate 6-digit secure code
    code = f"{secrets.randbelow(900000) + 100000}"

    # Store hashed code + expiry in DB
    user.set_twofa_code(code, minutes=15)
    db.session.commit()

    # Send email with verification code
    msg = Message(
        subject="Your 2FA Code",
        recipients=[user.email],
        body=f"Your verification code is: {code}\n\nThis code expires in 15 minutes.",
    )
    mail.send(msg)

    flash("Code sent to your email", "success")
    return redirect(url_for("auth.show_2fa_verification_form"))


@auth_bp.route("/login/2fa", methods=["POST"])
def verify_2fa_code():
    """
    Step 4: Verify submitted 2FA code and complete login.
    """
    # Ensure 2FA session exists
    user_id = session.get("2fa_user_id")
    if not user_id:
        return redirect(url_for("auth.login_form"))
    user = User.query.get(user_id)

    if not user:
        flash("Invalid 2FA session", "error")
        return redirect(url_for("auth.login_form"))

    # Retrieve user-entered code
    entered_code = (request.form.get("code") or "").strip()

    # Only email-based 2FA is supported for now
    if session.get("2fa_method") == "email":

        # Verify code using model logic (includes expiry + attempt limit)
        ok = user.verify_twofa_code(entered_code)

        if not ok:
            db.session.commit()  # persist attempt increment if model does it
            flash("Invalid code. Try again.", "error")
            return redirect(url_for("auth.show_2fa_verification_form"))

        # If successful, clear 2FA data and log user in
        user.clear_twofa_code()
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()

        # Clean up session
        session.pop("2fa_user_id", None)
        session.pop("2fa_method", None)

        # Log user in with flask-login
        login_user(user, remember=True)

        flash("2FA verified. Logged in.", "success")
        return redirect(url_for("profile.private_profile"))

    # Fallback (should not normally happen)
    flash("No 2FA method selected", "error")
    return redirect(url_for("auth.login_form"))


# ============================================================================================================== #
# Others
# ============================================================================================================== #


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


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    logout_user()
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
