from functools import wraps
from flask import session, flash, redirect, url_for
from app.models.User import User


def login_required(f):
    """
    Decorator to require login for a route
    If user is not logged in, redirects to login page
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):

        # If user is not logged in -> redirect to login
        user_id = session.get("user_id")
        if not user_id:
            flash("Please log in first", "error")
            return redirect(url_for("auth.login_form"))
        
        return f(*args, **kwargs)

    return decorated_function


def inject_user(f):
    """
    Decorator to inject current user into the route function
    If user is not logged in or does not exist, redirects to login page
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        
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

        return f(user=user, *args, **kwargs)

    return decorated_function
