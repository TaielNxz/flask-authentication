from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from flask import current_app

def generate_reset_token(email):
    s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return s.dumps(email, salt="password-reset")


def verify_reset_token(token, expiration=900): # 15 minutes
    s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        email = s.loads(token, salt="password-reset", max_age=expiration)
    except (SignatureExpired, BadSignature):
        return None
    return email


def generate_reset_email_body(reset_link):
    """Generate the password reset email body"""
    return f"""Hello,

Click the link below to reset your password:

{reset_link}

This link expires in 15 minutes.
If you did not request this, ignore this email.
"""
