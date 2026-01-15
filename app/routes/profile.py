from flask import Blueprint, redirect, url_for, render_template, flash, session
from app.models.User import User

profile_bp = Blueprint('profile', __name__)

@profile_bp.route("/profile/<int:user_id>", methods=["GET"])
def public_profile(user_id):
    # Retrieve user information
    user = User.query.get(user_id)
    if not user:
        flash("User not found", "error")
        return redirect(url_for("auth.home"))
    
    return render_template("profile/public_profile.html", user=user)

@profile_bp.route("/me", methods=["GET"])
def private_profile():
    # Retrieve user information
    user_id = session.get('user_id')
    if not user_id:
        flash("Please log in first", "error")
        return redirect(url_for("auth.login_form"))
    
    user = User.query.get(user_id)
    if not user:
        flash("User not found", "error")
        return redirect(url_for("auth.login_form"))
    return render_template("profile/private_profile.html", user=user)

@profile_bp.route("/me/edit", methods=["GET", "POST"])
def edit_profile():
    # ...existing code...
    return "Not implemented"

@profile_bp.route("/me/change-password", methods=["GET", "POST"])
def change_password():
    # ...existing code...
    return "Not implemented"
