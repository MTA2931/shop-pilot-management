"""Administrator management service for ShopPilot Management."""
from flask import current_app
from app.extensions import db
from app.models.user import User
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.backup import Backup
from app.models.activity_log import ActivityLog
from app.models.store_request import StoreRequest


def get_all_administrators():
    """Retrieve all administrators."""
    try:
        users = User.query.all()
        return users
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve administrators: {str(e)}")
        raise


def get_administrator(administrator_id):
    """Retrieve administrator details."""
    try:
        user = User.query.get_or_404(administrator_id)
        return user
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve administrator {administrator_id}: {str(e)}")
        raise


def create_administrator(username, email, role="ADMIN"):
    """Create a new administrator."""
    try:
        # Validate email uniqueness
        if User.query.filter_by(email=email).first():
            raise ValueError("Email already registered")
        
        # Validate role
        valid_roles = ["Admin", "Super Admin", "Developer"]
        if role not in valid_roles:
            raise ValueError(f"Invalid role. Must be one of: {', '.join(valid_roles)}")
        
        # Hash password securely
        from werkzeug.security import generate_password_hash
        temporary_password = "temp_password_123"
        hashed_password = generate_password_hash(temporary_password)
        
        user = User(
            username=username,
            email=email,
            role=role,
            password_hash=hashed_password,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()
        return user
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to create administrator: {str(e)}")
        raise


def update_administrator(administrator_id, **kwargs):
    """Update administrator information."""
    try:
        user = User.query.get_or_404(administrator_id)
        
        # Prevent role escalation beyond Developer
        if "role" in kwargs and kwargs["role"] not in ["Admin", "Super Admin", "Developer"]:
            raise ValueError("Invalid role")
        
        # Prevent deactivating the last Developer
        if kwargs.get("is_active") == False:
            developer_count = User.query.filter_by(role="Developer", is_active=True).count()
            if developer_count <= 1 and user.role == "Developer":
                raise ValueError("Cannot deactivate the last active Developer account")
        
        # Update allowed fields
        allowed_fields = ["username", "email", "role", "is_active"]
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(user, key, value)
        
        # Validate email uniqueness if being updated
        if "email" in kwargs and kwargs["email"] != user.email:
            if User.query.filter_by(email=kwargs["email"]).first():
                raise ValueError("Email already registered")
        
        db.session.add(user)
        db.session.commit()
        return user
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to update administrator {administrator_id}: {str(e)}")
        raise


def reset_administrator_password(administrator_id):
    """Reset administrator password securely."""
    try:
        user = User.query.get_or_404(administrator_id)
        from werkzeug.security import generate_password_hash
        user.password_hash = generate_password_hash("temp_password_123")
        db.session.add(user)
        db.session.commit()
        return user
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to reset password for administrator {administrator_id}: {str(e)}")
        raise


def delete_administrator(administrator_id):
    """Delete an administrator."""
    try:
        user = User.query.get_or_404(administrator_id)
        
        # Prevent deletion of the last Developer
        if user.role == "Developer":
            developer_count = User.query.filter_by(role="Developer").count()
            if developer_count <= 1:
                raise ValueError("Cannot delete the last Developer account")
        
        db.session.delete(user)
        db.session.commit()
        return user
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to delete administrator {administrator_id}: {str(e)}")
        raise