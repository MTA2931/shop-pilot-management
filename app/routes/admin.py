"""Admin routes for ShopPilot Management."""
from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models.user import User
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.domain import Domain
from app.models.backup import Backup
from app.models.activity_log import ActivityLog
from app.models.store_request import StoreRequest
from app.services.authorization_service import (
    require_auth, require_role, require_permission,
    can_manage_administrators, can_access_admin_panel,
    can_create_store, can_edit_store,
    can_approve_store_requests, can_manage_hosting, can_manage_backups
)
import os
from datetime import datetime
from flask import current_app

admin = Blueprint('admin', __name__, url_prefix='/admin')


@admin.route('/')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
@require_permission("view_dashboard")
def dashboard():
    """Admin dashboard."""
    if not current_user.has_permission('view_dashboard'):
        abort(403)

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

    latest_backups = (
        Backup.query
        .order_by(Backup.backup_date.desc())
        .limit(5)
        .all()
    )

    recent_activities = (
        ActivityLog.query
        .order_by(ActivityLog.timestamp.desc())
        .limit(10)
        .all()
    )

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

@login_required
@require_role('SUPER ADMIN', 'DEVELOPER')
def init_default_admin():
    """Initialize the default administrator account."""
    from extensions import db
    from models.user import User
    from werkzeug.security import generate_password_hash
    
    # Check if any administrator exists
    existing_admin = User.query.filter_by(role='ADMIN').first()
    if existing_admin:
        flash('Default administrator already exists. Skipping initialization.', 'info')
        return
    
    # Read credentials from environment variables
    username = os.environ.get('DEFAULT_ADMIN_USERNAME', 'admin')
    password = os.environ.get('DEFAULT_ADMIN_PASSWORD', 'admin123')
    
    # Create the default administrator
    admin_user = User(
        username=username,
        email=f"{username}@shoppilot-management.local",
        role='ADMIN',
        is_active=True,
    )
    admin_user.set_password(password)
    
    db.session.add(admin_user)
    db.session.commit()
    
    # Record activity
    from app.models.activity_log import ActivityLog
    from flask import has_request_context, request
    ip = os.environ.get('FLASK_ADMIN_IP', '127.0.0.1')
    if has_request_context():
        ip = request.remote_addr
    
    log = ActivityLog(
        actor_id=None,
        target_type='administrator',
        target_id=admin_user.id,
        description=f'Default administrator initialized: {username}',
        ip_address=ip,
    )
    db.session.add(log)
    db.session.commit()
    
    flash(f'Default administrator created: {username} (role: ADMIN)', 'success')

@admin.route('/shops')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def shops_list():
    """List all shops."""
    from app.services.shop_service import get_all_stores

    filters = {}
    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('search'):
        filters['search'] = request.args.get('search')

    shops, pagination = get_all_stores(filters=filters)

    return render_template(
        'admin/shops/index.html',
        title='Stores',
        shops=shops,
        pagination=pagination,
        current_filters=filters,
    )


@admin.route('/shops/create', methods=['GET', 'POST'])
@login_required
@require_permission('create_store')
def create_shop():
    """Create a new shop."""
    from app.services.shop_service import create_store

    if request.method == 'POST':
        try:
            shop = create_store(request.form, current_user)
            flash(f'Shop "{shop.name}" created successfully.', 'success')
            return redirect(url_for('admin.shops_list'))
        except ValueError as e:
            flash(str(e), 'error')

    return render_template('admin/shops/create.html', title='Create Store')


@admin.route('/shops/<int:shop_id>')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def shop_detail(shop_id):
    """Display shop details."""

    from app.services.shop_service import get_store_with_hosting

    shop = get_store_with_hosting(shop_id)

    return render_template(
        'admin/shops/detail.html',
        title=f'Shop Details - {shop.name}',
        shop=shop,
    )

@admin.route("/shops/<int:shop_id>/edit", methods=["GET", "POST"])
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def edit_shop(shop_id):
    shop = Shop.query.get_or_404(shop_id)

    if request.method == "POST":
        # Update shop fields here
        pass

    return render_template(
        "admin/shops/edit.html",
        shop=shop
    )

@admin.route('/hosting')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def hosting_list():
    """List hosting records."""
    shops = Shop.query.all()
    return render_template(
        'admin/hosting/index.html',
        title='Hosting Status',
        shops=shops,
    )

@admin.route('/hosting/<int:shop_id>')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def hosting_detail(shop_id):
    """Display hosting details for a specific shop."""

    shop = Shop.query.get_or_404(shop_id)

    hosting_accounts = HostingAccount.query.filter_by(
        shop_id=shop.id
    ).all()

    return render_template(
        'admin/hosting/detail.html',
        title=f'Hosting Details - {shop.name}',
        shop=shop,
        hosting_accounts=hosting_accounts,
    )

@admin.route('/hosting/create', methods=['GET', 'POST'])
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
@require_permission('create_hosting')
def create_hosting():
    """Create a new hosting account."""
    from app.services.hosting_service import create_hosting

    shops = Shop.query.all()

    if request.method == 'POST':
        try:
            hosting = create_hosting(request.form, current_user)
            flash(f'Account hosting "{hosting.hosting_name}" created successfully.', 'success')
            return redirect(url_for('admin.hosting_list'))
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash(f'Error creating hosting account: {str(e)}', 'error')

    return render_template(
        'admin/hosting/create.html',
        title='Create Hosting Account',
        shops=shops,
    )




@admin.route('/backups')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def backups_list():
    """List backups."""
    from app.services.backup_service import get_all_backups

    filters = {}
    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('shop_id'):
        filters['shop_id'] = int(request.args.get('shop_id'))

    backups, pagination = get_all_backups(filters=filters)

    return render_template(
        'admin/backups/index.html',
        title='Backups',
        backups=backups,
        current_filters=filters,
    )


@admin.route('/activities')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def activities_list():
    """List activities."""
    from app.services.activity_service import get_recent_activities

    page = request.args.get('page', 1, type=int)
    per_page = 20
    activities, pagination = get_recent_activities(page=page, per_page=per_page)

    return render_template(
        'admin/activities/index.html',
        title='Activities',
        activities=activities,
        pagination=pagination,
    )


@admin.route('/administrators')
@login_required
@require_role('SUPER ADMIN', 'DEVELOPER')
def administrators_list():
    """List administrators."""
    from app.services.admin_service import get_all_administrators

    users = User.query.all()
    return render_template(
        'admin/administrators/index.html',
        title='Administrators',
        users=users,
    )


@admin.route('/requests')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def requests_list():
    """List store requests."""
    from app.services.store_request_service import get_all_requests

    page = request.args.get('page', 1, type=int)
    per_page = 20
    requests, pagination = get_all_requests(page=page, per_page=per_page)

    return render_template(
        'admin/requests/index.html',
        title='Store Requests',
        requests=requests,
        pagination=pagination,
    )


@admin.route('/settings')
@login_required
@require_role('SUPER ADMIN', 'DEVELOPER')
def settings():
    """Settings page."""
    from app.services.setting_service import get_all_settings

    settings = get_all_settings()
    return render_template(
        'admin/settings/index.html',
        title='Settings',
        settings=settings,
    )

@admin.route("/debug-access")
@login_required
def debug_access():

    return {
        "username": current_user.username,
        "role": current_user.role,
        "is_authenticated": current_user.is_authenticated,
        "is_active": current_user.is_active,
        "view_dashboard": current_user.has_permission(
            "view_dashboard"
        ),
        "manage_administrators": current_user.has_permission(
            "manage_administrators"
        ),
    }