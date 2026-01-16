from flask import Blueprint, redirect, url_for, render_template, flash, request
from app.models.User import User
from app.utils.db import db
from app.utils.decorators import inject_user, login_required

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
@inject_user
def private_profile(user):
    return render_template("profile/private_profile.html", user=user)


@profile_bp.route("/me/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    return "Not implemented"


@profile_bp.route("/me/change-password", methods=["GET"])
@login_required
def change_password_form():
    return render_template("profile/change_password.html")


@profile_bp.route("/me/change-password", methods=["POST"])
@inject_user
def change_password(user):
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
