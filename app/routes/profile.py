from flask import Blueprint, redirect, url_for, render_template, flash, session, request
from app.models.User import User
from app.utils.db import db

profile_bp = Blueprint("profile", __name__)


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
    user_id = session.get("user_id")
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


@profile_bp.route("/me/change-password", methods=["GET"])
def change_password_form():
    # If user is not logged in -> redirect to login
    user_id = session.get("user_id")
    if not user_id:
        flash("Please log in first", "error")
        return redirect(url_for("auth.login_form"))

    # Else -> render change password form
    return render_template("profile/change_password.html")


@profile_bp.route("/me/change-password", methods=["POST"])
def change_password():
    
    # =============================================================================== #
    # User Authentication
    # =============================================================================== #
    
    # Check if user is logged in
    user_id = session.get("user_id")
    if not user_id:
        flash("Please log in first", "error")
        return redirect(url_for("auth.login_form"))

    # Check if user exists
    user = User.query.get(user_id)
    if not user:
        flash("User not found", "error")
        return redirect(url_for("auth.login_form"))
    
    # =============================================================================== #
    # Form Data Validation
    # =============================================================================== #

    # Retrieve form data
    current_password = request.form.get("current_password", "").strip()
    new_password = request.form.get("new_password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    # Verify if fields are empty
    if not current_password or not new_password or not confirm_password:
        flash("All fields are required", "error")
        return redirect(url_for("profile.change_password_form"))
    
    # Verify if "current password" is correct
    if user.password != current_password:
        flash("Current password is incorrect", "error")
        return redirect(url_for("profile.change_password_form"))

    # Verify if "new password" and "confirm password" match
    if new_password != confirm_password:
        flash("New passwords do not match", "error")
        return redirect(url_for("profile.change_password_form"))

    # Verify if "new password" is different from "current password"
    if new_password == current_password:
        flash("New password must be different from current password", "error")
        return redirect(url_for("profile.change_password_form"))

    # =============================================================================== #
    # Update Password
    # =============================================================================== #
    
    try:
        user.password = new_password
        db.session.commit()
        flash("Password changed successfully", "success")
        return redirect(url_for("profile.private_profile"))
    except Exception as e:
        db.session.rollback()
        flash(f"Error changing password: {str(e)}", "error")
        return redirect(url_for("profile.change_password_form"))
