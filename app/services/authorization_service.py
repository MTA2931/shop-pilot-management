"""Authorization service for ShopPilot Management role-based access control."""
from flask_login import current_user


def require_auth(f):
    """Decorator to require authentication."""
    from flask import login_required, abort, redirect, url_for
    import functools

    @functools.wraps(f)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            from flask_login import login_url
            return login_url()
        return f(*args, **kwargs)
    return wrapped


def require_role(*allowed_roles):
    """Decorator to require specific role(s)."""
    from flask import abort
    import functools

    def decorator(f):
        @functools.wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                from flask_login import login_url
                return login_url()
            # Normalize role comparison: strip whitespace and compare uppercase
            user_role = getattr(current_user, 'role', '').strip().upper()
            allowed_normalized = [r.strip().upper() for r in allowed_roles]
            if user_role not in allowed_normalized:
                from flask import current_app
                current_app.logger.warning(
                    f'Authorized access denied for {current_user.username} '
                    f'(role: {current_user.role}) attempting {f.__name__}'
                )
                abort(403)
            return f(*args, **kwargs)
        return wrapped
    return decorator


def require_permission(permission):
    """Decorator to require a specific permission."""
    from flask import abort
    import functools

    def decorator(f):
        @functools.wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                from flask_login import login_url
                return login_url()
            if not current_user.has_permission(permission):
                from flask import current_app
                current_app.logger.warning(
                    f'Permission denied for {current_user.username} '
                    f'attending {permission} on {f.__name__}'
                )
                abort(403)
            return f(*args, **kwargs)
        return wrapped
    return decorator


def can_manage_administrators():
    """Check if current user can manage administrators."""
    return current_user.is_authenticated and current_user.has_permission('manage_administrators')


def can_access_admin_panel():
    """Check if current user can access admin panel."""
    return current_user.is_authenticated and current_user.has_permission('view_dashboard')


def can_create_store():
    """Check if current user can create stores."""
    return current_user.is_authenticated and current_user.has_permission('create_store')


def can_edit_store():
    """Check if current user can edit stores."""
    return current_user.is_authenticated and current_user.has_permission('edit_store')


def can_approve_store_requests():
    """Check if current user can approve store requests."""
    return current_user.is_authenticated and current_user.has_permission('approve_store_requests')


def can_manage_hosting():
    """Check if current user can manage hosting."""
    return current_user.is_authenticated and current_user.has_permission('update_hosting')


def can_manage_backups():
    """Check if current user can manage backup records."""
    return current_user.is_authenticated and current_user.has_permission('create_backup')