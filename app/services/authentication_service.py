"""Authentication service for ShopPilot Management."""
from datetime import datetime, timezone
from flask import current_app
from app.extensions import db
from app.models.user import User
from app.models.activity_log import ActivityLog


def authenticate_user(username, password):
    """Authenticate a user by username and password."""
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        # Update last login
        user.last_login_at = datetime.now(timezone.utc)
        # Capture IP from request context if available
        import flask
        user.last_login_ip = flask.request.remote_addr if flask.has_request_context() else None
        db.session.add(user)
        db.session.commit()

        # Record activity
        try:
            from flask import session
            ip = flask.request.remote_addr if flask.has_request_context() else None
            log = ActivityLog(
                actor_id=user.id,
                action='login',
                target_type='administrator',
                target_id=user.id,
                description=f'User logged in',
                ip_address=ip,
            )
            db.session.add(log)
        except Exception:
            pass

        return user
    return None


def revoke_user_session(user_id):
    """Revoke a user session (logout)."""
    user = User.query.get(user_id)
    if user:
        # Record activity
        try:
            import flask
            ip = flask.request.remote_addr if flask.has_request_context() else None
            log = ActivityLog(
                actor_id=user_id,
                action='logout',
                target_type='administrator',
                target_id=user_id,
                description=f'User logged out',
                ip_address=ip,
            )
            db.session.add(log)
        except Exception:
            pass
        db.session.commit()


def get_current_user_permissions():
    """Get permissions for the current logged-in user."""
    from flask_login import current_user
    if current_user.is_authenticated:
        return current_user.has_permission
    return lambda perm: False