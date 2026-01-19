from app.utils.db import db
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
import hashlib
import hmac

MAX_2FA_ATTEMPTS = 5

class User(UserMixin, db.Model):
    __tablename__ = "users"

    # Basic user fields
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    
    # Additional profile fields
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(200), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    profile_picture = db.Column(db.String(255), nullable=True)
    
    # Account status
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    
    # Timestamps (use timezone-aware defaults)
    created_at = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc),)
    last_login = db.Column(db.DateTime, nullable=True)

    # 2FA fields
    twofa_secret = db.Column(db.String(64), nullable=True) # For TOTP secret storage
    twofa_enabled = db.Column(db.Boolean, default=False)  # Is 2FA enabled
    twofa_code_hash = db.Column(db.String(64), nullable=True) # SHA-256 hash of email code
    twofa_code_expires = db.Column(db.DateTime(timezone=True), nullable=True) # Expiry time for email code
    twofa_code_attempts = db.Column(db.Integer, default=0) # Number of attempts for email code

    # Password helpers
    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    # 2FA helpers
    def set_twofa_code(self, code: str, minutes: int = 15):
        """Store hashed code and expiry (call db.session.commit() after)."""
        self.twofa_code_hash = hashlib.sha256(code.encode()).hexdigest()
        self.twofa_code_expires = datetime.now(timezone.utc) + timedelta(minutes=minutes)
        self.twofa_code_attempts = 0

    def clear_twofa_code(self):
        """Clear stored 2FA code data (call db.session.commit() after)."""
        self.twofa_code_hash = None
        self.twofa_code_expires = None
        self.twofa_code_attempts = 0

    def verify_twofa_code(self, entered_code: str) -> bool:
        """Return True if code matches and not expired (uses constant-time compare).
        Enforces MAX_2FA_ATTEMPTS. Call db.session.commit() after modifications.
        """
        # Check if code is set
        if not self.twofa_code_hash or not self.twofa_code_expires:
            return False

        # Check attempts and expiry
        if self.twofa_code_attempts >= MAX_2FA_ATTEMPTS:
            return False

        # Convert expiry to timezone-aware for comparison
        expires = self.twofa_code_expires
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)

        # Check expiry
        if datetime.now(timezone.utc) > expires:
            return False
    
        # Calculate the SHA-256 hash of the entered code for secure comparison with stored hash
        attempt_hash = hashlib.sha256(entered_code.encode()).hexdigest()
        
        # If matches -> reset attempts and return True
        if hmac.compare_digest(attempt_hash, self.twofa_code_hash):
            self.twofa_code_attempts = 0
            return True

        # If failure -> increment attempts and return False
        self.twofa_code_attempts += 1
        return False

    def enable_twofa(self, secret: str):
        self.twofa_secret = secret
        self.twofa_enabled = True

    def disable_twofa(self):
        self.twofa_secret = None
        self.twofa_enabled = False

    def __init__(self, fullname: str, email: str, password: str):
        self.fullname = fullname
        self.email = email
        self.set_password(password)

    def __repr__(self):
        return f"<User {self.email}>"