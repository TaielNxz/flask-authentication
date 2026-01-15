from flask import Blueprint, request, redirect, url_for, render_template
from app.models.User import User
from app.utils.db import db
from flask import flash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/", methods=["GET"])
def home():
    users = User.query.all()
    return render_template("index.html", users=users)