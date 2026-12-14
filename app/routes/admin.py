"""Admin routes for ShopPilot Management."""
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.backup import Backup
from app.models.activity_log import ActivityLog
from app.models.store_request import StoreRequest
from app.services.authorization_service import (
    require_auth, require_role, require_permission,
    can_manage_administrators, can_access_admin_panel,
    can_create_store, can_edit_store,
    can_approve_store_requests, can_manage_hosting, can_manage_backups
)

admin = Blueprint('admin', __name__, url_prefix='/admin')


@admin.route('/')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def dashboard():
    """Admin dashboard."""
    if not current_user.has_permission('view_dashboard'):
        from flask import abort(403)

    total_stores = Shop.query.count()
    active_stores = Shop.query.filter_by(status='Active').count()
    inactive_stores = Shop.query.filter_by(status='Inactive').count()
    pending_requests = StoreRequest.query.filter_by(status='Pending').count()

    total_hosting = HostingAccount.query.count()
    hosting_with_warnings = 0
    for hosting in HostingAccount.query.all():
        days = hosting.days_until_expiration
        if days is not None and days <= 30:
            hosting_with_warnings += 1

    latest_backups = Backup.query.order_by(Backup.backup_date.desc()).limit(5).all()
    recent_activities = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(10).all()

    return render_template(
        'admin/dashboard.html',
        title='Dashboard',
        total_stores=total_stores,
        active_stores=active_stores,
        inactive_stores=inactive_stores,
        pending_requests=pending_requests,
        total_hosting=total_hosting,
        hosting_with_warnings=hosting_with_warnings,
        latest_backups=latest_backups,
        recent_activities=recent_activities,
    )