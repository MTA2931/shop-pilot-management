"""User model for ShopPilot Management administrators."""
from datetime import datetime, timezone

from app.extensions import db


class User(db.Model):
    """Administrator user model."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='ADMIN', nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    last_login_ip = db.Column(db.String(45))
    last_login_at = db.Column(db.DateTime(timezone=True))
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    # We don't back-populate 'shops' from the admin side; shops have their own owner_id

    def set_password(self, password):
        """Hash and set the password."""
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check if password matches hash."""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

    @property
    def is_authenticated(self):
        return self.is_active

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

    @property
    def is_admin(self):
        """Check if user has ADMIN role."""
        return self.role == 'ADMIN'

    @property
    def is_super_admin(self):
        """Check if user has SUPER ADMIN role."""
        return self.role == 'SUPER ADMIN'

    @property
    def is_developer(self):
        """Check if user has DEVELOPER role."""
        return self.role == 'DEVELOPER'

    def has_permission(self, permission):
        """Check whether this user has a specific permission."""

        role = " ".join(
            str(self.role or "").strip().upper().split()
        )

        permissions = {
            "ADMIN": {
                "view_dashboard",
                "view_stores",
                "view_hosting",
                "view_backups",
                "view_activities",
                "view_store_requests",
            },

            "SUPER ADMIN": {
                "view_dashboard",
                "view_stores",
                "view_hosting",
                "view_backups",
                "view_activities",
                "view_store_requests",
                "create_store",
                "edit_store",
                "activate_store",
                "deactivate_store",
                "archive_store",
                "create_hosting",
                "update_hosting",
                "create_backup",
                "update_backup",
                "approve_store_request",
                "reject_store_request",
            },

            "DEVELOPER": {
                "view_dashboard",
                "view_stores",
                "view_hosting",
                "view_backups",
                "view_activities",
                "view_store_requests",
                "create_store",
                "edit_store",
                "activate_store",
                "deactivate_store",
                "archive_store",
                "create_hosting",
                "update_hosting",
                "create_backup",
                "update_backup",
                "approve_store_request",
                "reject_store_request",
                "manage_administrators",
                "create_administrator",
                "edit_administrator",
                "delete_administrator",
                "system_settings",
            },
        }

        return permission in permissions.get(role, set())