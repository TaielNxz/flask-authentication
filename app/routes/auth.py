from flask import Blueprint, request, redirect, url_for, render_template, flash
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
    
    return redirect(url_for("auth.home"))