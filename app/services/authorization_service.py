"""Authorization service for ShopPilot Management."""

import functools
from flask import abort, current_app, redirect, request, url_for
from flask_login import current_user


# ============================================================
# Role Configuration
# ============================================================

VALID_ROLES = {
    "ADMIN",
    "SUPER ADMIN",
    "DEVELOPER",
}


def normalize_role(role):
    """Normalize role values for consistent comparison."""
    return " ".join(
        str(role or "").strip().upper().split()
    )


# ============================================================
# Authentication
# ============================================================

def require_auth(f):
    """Require an authenticated and active user."""

    @functools.wraps(f)
    def wrapped(*args, **kwargs):

        if not current_user.is_authenticated:
            return redirect(
                url_for("auth.login", next=request.url)
            )

        if not current_user.is_active:
            abort(403)

        return f(*args, **kwargs)

    return wrapped


# ============================================================
# Role-Based Access Control
# ============================================================

def require_role(*allowed_roles):
    """Require the current user to have one of the specified roles."""

    normalized_allowed = {
        normalize_role(role)
        for role in allowed_roles
    }

    def decorator(f):

        @functools.wraps(f)
        def wrapped(*args, **kwargs):

            if not current_user.is_authenticated:
                return redirect(
                    url_for("auth.login", next=request.url)
                )

            if not current_user.is_active:
                abort(403)

            user_role = normalize_role(
                getattr(current_user, "role", None)
            )

            if user_role not in normalized_allowed:

                current_app.logger.warning(
                    "Role access denied | "
                    "user_id=%s | username=%s | "
                    "user_role=%s | allowed_roles=%s | endpoint=%s",
                    current_user.get_id(),
                    current_user.username,
                    user_role,
                    sorted(normalized_allowed),
                    request.endpoint,
                )

                abort(403)

            return f(*args, **kwargs)

        return wrapped

    return decorator


# ============================================================
# Permission-Based Access Control
# ============================================================

def require_permission(permission):
    """Require a specific permission."""

    def decorator(f):

        @functools.wraps(f)
        def wrapped(*args, **kwargs):

            if not current_user.is_authenticated:
                return redirect(
                    url_for("auth.login", next=request.url)
                )

            if not current_user.is_active:
                abort(403)

            current_app.logger.warning(
                "USER DEBUG | CLASS=%s | MODULE=%s | ROLE=%s | HAS_PERMISSION=%s",
                type(current_user).__name__,
                type(current_user).__module__,
                getattr(current_user, "role", None),
                hasattr(current_user, "has_permission"),
            )

            has_access = current_user.has_permission(permission)

            if not has_access:

                current_app.logger.warning(
                    "Permission access denied | "
                    "user_id=%s | username=%s | "
                    "role=%s | permission=%s | endpoint=%s",
                    current_user.get_id(),
                    current_user.username,
                    getattr(current_user, "role", None),
                    permission,
                    request.endpoint,
                )

                abort(403)

            return f(*args, **kwargs)

        return wrapped

    return decorator


# ============================================================
# Access Helpers
# ============================================================

def _has_permission(permission):
    """Safely check whether the current user has a permission."""

    if not current_user.is_authenticated:
        return False

    if not current_user.is_active:
        return False

    return current_user.has_permission(permission)


def can_manage_administrators():
    """Check administrator management permission."""
    return _has_permission("manage_administrators")


def can_access_admin_panel():
    """Check admin dashboard access permission."""
    return _has_permission("view_dashboard")


def can_view_stores():
    """Check store viewing permission."""
    return _has_permission("view_stores")


def can_create_store():
    """Check store creation permission."""
    return _has_permission("create_store")


def can_edit_store():
    """Check store editing permission."""
    return _has_permission("edit_store")


def can_activate_store():
    """Check store activation permission."""
    return _has_permission("activate_store")


def can_deactivate_store():
    """Check store deactivation permission."""
    return _has_permission("deactivate_store")


def can_archive_store():
    """Check store archive permission."""
    return _has_permission("archive_store")


def can_manage_hosting():
    """Check hosting management permission."""
    return _has_permission("update_hosting")


def can_view_hosting():
    """Check hosting viewing permission."""
    return _has_permission("view_hosting")


def can_manage_backups():
    """Check backup creation permission."""
    return _has_permission("create_backup")


def can_view_backups():
    """Check backup viewing permission."""
    return _has_permission("view_backups")


def can_view_activities():
    """Check activity log viewing permission."""
    return _has_permission("view_activities")


def can_view_store_requests():
    """Check store request viewing permission."""
    return _has_permission("view_store_requests")


def can_approve_store_requests():
    """Check store request approval permission."""
    return _has_permission("approve_store_request")


def can_reject_store_requests():
    """Check store request rejection permission."""
    return _has_permission("reject_store_request")


def can_manage_system_settings():
    """Check system settings management permission."""
    return _has_permission("system_settings")


# ============================================================
# Role Helpers
# ============================================================

def has_role(*roles):
    """Check whether current user has one of the specified roles."""

    if not current_user.is_authenticated:
        return False

    if not current_user.is_active:
        return False

    user_role = normalize_role(
        getattr(current_user, "role", None)
    )

    allowed_roles = {
        normalize_role(role)
        for role in roles
    }

    return user_role in allowed_roles


def is_admin():
    """Check whether current user is an Admin."""
    return has_role("ADMIN")


def is_super_admin():
    """Check whether current user is a Super Admin."""
    return has_role("SUPER ADMIN")


def is_developer():
    """Check whether current user is a Developer."""
    return has_role("DEVELOPER")


def is_privileged_user():
    """Check whether current user has a privileged system role."""
    return has_role(
        "ADMIN",
        "SUPER ADMIN",
        "DEVELOPER",
    )
