from flask import Blueprint, request, redirect, url_for, render_template, flash, session
from app.models.User import User
from app.utils.db import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/", methods=["GET"])
def home():
    users = User.query.all()
    return render_template("index.html", users=users)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    # Handle GET request
    if request.method == "GET":
        return render_template("register.html")
    
    # Handle POST request
    fullname = request.form.get("fullname", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    
    # Check for missing fields
    if not fullname or not email or not password:
        flash("All fields are required", "error")
        return redirect(url_for("auth.register"))

    # Check if email already exists
    if User.query.filter_by(email=email).first():
        flash("Email already registered", "error")
        return redirect(url_for("auth.register"))
    
    try:
        new_user = User(fullname=fullname, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("User created successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error creating user: {str(e)}", "error")

    return redirect(url_for("auth.home"))

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Handle GET request
    if request.method == "GET":
        return render_template("login.html")
    
    # Handle POST request
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    
    # Fetch user by email
    user = User.query.filter_by(email=email).first()
    
    # Validate credentials
    if not user or user.password != password:
        flash("Invalid credentials", "error")
        return redirect(url_for("auth.login"))
    
    flash("Logged in successfully", "success")
    session['user_id'] = user.id
    
    return redirect(url_for("auth.personal_profile"))

@auth_bp.route("/profile", methods=["GET"])
def profile():
    user_id = session.get('user_id')
    
    if not user_id:
        flash("Please log in first", "error")
        return redirect(url_for("auth.login"))
    
    user = User.query.get(user_id)
    
    if not user:
        flash("User not found", "error")
        return redirect(url_for("auth.login"))
    
    return render_template("profile.html", user=user)

@auth_bp.route("/profile/<int:user_id>", methods=["GET"])
def public_profile(user_id):
    user = User.query.get(user_id)
    if not user:
        flash("User not found", "error")
        return redirect(url_for("auth.home"))
    return render_template("public_profile.html", user=user)

@auth_bp.route("/me", methods=["GET"])
def personal_profile():
    user_id = session.get('user_id')
    if not user_id:
        flash("Please log in first", "error")
        return redirect(url_for("auth.login"))
    user = User.query.get(user_id)
    if not user:
        flash("User not found", "error")
        return redirect(url_for("auth.login"))
    return render_template("personal_profile.html", user=user)

@auth_bp.route("/me/edit", methods=["GET", "POST"])
def edit_profile():
    # ...existing code...
    return "Not implemented"

@auth_bp.route("/me/change-password", methods=["GET", "POST"])
def change_password():
    # ...existing code...
    return "Not implemented"

@auth_bp.route("/logout", methods=["GET"])
def logout():
    session.pop('user_id', None)
    flash("Logged out successfully", "success")
    return redirect(url_for("auth.home"))