from tkinter import Message
from flask import Blueprint, request, redirect, url_for, render_template, flash, session
from app.models.User import User
from app.utils.db import db
from app.utils.email import send_reset_email, generate_reset_token, verify_reset_token
from flask_mail import Message
from app import mail

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
def home():
    users = User.query.all()
    return render_template("index.html", users=users)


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

    try:
        new_user = User(fullname=fullname, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("User created successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error creating user: {str(e)}", "error")

    return redirect(url_for("auth.home"))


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
    if not user or user.password != password:
        flash("Invalid credentials", "error")
        return redirect(url_for("auth.login_form"))

    flash("Logged in successfully", "success")

    # Store user ID in session
    session["user_id"] = user.id

    return redirect(url_for("profile.private_profile"))


@auth_bp.route("/logout", methods=["GET"])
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
    # Retrieve email from form
    email = request.form.get("email", "").strip()
    if not email:
        flash("Email is required", "error")
        return redirect(url_for("auth.forgot_password_form"))
    
    # Find user by email
    user = User.query.filter_by(email=email).first()
    
    # If user exists, send test email
    if user:
        msg = Message(
            subject="Test Email from Flask",
            recipients=[email],
            body="Test email from password reset.",
        )
        mail.send(msg)
    
    flash("If that email exists, a password reset link has been sent", "success")
    return redirect(url_for("auth.login_form"))