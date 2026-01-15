from flask import Blueprint, request, redirect, url_for, render_template, flash, session
from app.models.User import User
from app.utils.db import db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
def home():
    users = User.query.all()
    return render_template("index.html", users=users)


@auth_bp.route("/register", methods=["GET"])
def register_form():
    return render_template("register.html")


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
    return render_template("login.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Retrieve form data
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    # Fetch user by email
    user = User.query.filter_by(email=email).first()

    # Validate credentials
    if not user or user.password != password:
        flash("Invalid credentials", "error")
        return redirect(url_for("auth.login"))

    flash("Logged in successfully", "success")

    # Store user ID in session
    session["user_id"] = user.id

    return redirect(url_for("profile.personal_profile"))  # Changed from auth.personal_profile


@auth_bp.route("/logout", methods=["GET"])
def logout():
    session.pop("user_id", None)
    flash("Logged out successfully", "success")
    return redirect(url_for("auth.home"))
