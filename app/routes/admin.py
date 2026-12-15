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
    shop = Shop.query.get_or_404(shop_id)

    return render_template(
        'admin/hosting/detail.html',
        title=f'Hosting Details - {shop.name}',
        shop=shop,
    )

@admin.route('/hosting/create', methods=['GET', 'POST'])
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
@require_permission('create_hosting')
def create_hosting(form_data, admin_user):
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


def _parse_form_date(value):
    """Convert an HTML date/datetime value into a Python datetime."""
    value = (value or "").strip()

    if not value:
        return None

    for date_format in ("%Y-%m-%d", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(value, date_format)
        except ValueError:
            continue

    raise ValueError(f"Invalid date format: {value}")

def _form_bool(value):
    """Convert checkbox values to booleans."""
    return str(value or "").lower() in ("1", "true", "on", "yes")

def _form_int(form, key, default=None):
    """Safely convert an optional form field to integer."""
    value = (form.get(key) or "").strip()

    if not value:
        return default

    try:
        return int(value)
    except ValueError:
        raise ValueError(f"مقدار فیلد {key} باید عددی باشد.")

@admin.route('/hosting/<int:hosting_id>/edit', methods=['GET', 'POST'])
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
@require_permission('update_hosting')
def edit_hosting(hosting_id):
    """Edit a hosting account and its associated domains."""

    hosting = HostingAccount.query.get_or_404(hosting_id)
    shops = Shop.query.order_by(Shop.name.asc()).all()

    if request.method == 'POST':
        try:
            form = request.form

            # -----------------------------------------
            # Validate shop
            # -----------------------------------------
            shop_id = _form_int(form, 'shop_id')

            if not shop_id:
                raise ValueError('لطفاً یک فروشگاه انتخاب کنید.')

            shop = Shop.query.get(shop_id)

            if not shop:
                raise ValueError('فروشگاه انتخاب‌شده وجود ندارد.')

            existing_hosting = HostingAccount.query.filter(
                HostingAccount.shop_id == shop_id,
                HostingAccount.id != hosting.id
            ).first()

            if existing_hosting:
                raise ValueError(
                    'این فروشگاه قبلاً یک حساب هاستینگ دارد.'
                )

            # -----------------------------------------
            # Required fields
            # -----------------------------------------
            required_fields = {
                'hosting_name': 'نام هاست',
                'hosting_provider': 'ارائه‌دهنده هاست',
                'hosting_type': 'نوع هاست',
                'server_operating_system': 'سیستم‌عامل سرور',
            }

            for field, label in required_fields.items():
                if not (form.get(field) or '').strip():
                    raise ValueError(f'فیلد {label} الزامی است.')

            # -----------------------------------------
            # Hosting information
            # -----------------------------------------
            hosting.shop_id = shop_id

            string_fields = [
                'hosting_name',
                'hosting_provider',
                'hosting_type',
                'server_operating_system',
                'server_location',
                'server_ip',
                'hostname',
                'control_panel',
                'control_panel_url',
                'package_name',
                'primary_domain',
                'billing_cycle',
                'currency',
                'payment_status',
                'invoice_reference',
                'hosting_panel_url',
                'panel_username',
                'ftp_host',
                'ftp_port',
                'ssh_port',
                'status',
            ]

            for field in string_fields:
                if field in form:
                    value = (form.get(field) or '').strip()
                    setattr(hosting, field, value or None)

            text_fields = [
                'additional_features_notes',
                'payment_notes',
                'access_notes',
                'hosting_notes',
            ]

            for field in text_fields:
                if field in form:
                    setattr(hosting, field, form.get(field) or None)

            # -----------------------------------------
            # Numeric fields
            # -----------------------------------------
            numeric_fields = {
                'disk_space_gb': 0,
                'bandwidth_gb': 0,
                'ram_gb': 0,
                'cpu_cores': 1,
                'websites_allowed': 1,
                'databases_allowed': 1,
                'email_accounts_allowed': 1,
                'daily_traffic_limit_gb': None,
                'price': None,
            }

            for field, default in numeric_fields.items():
                if field in form:
                    setattr(
                        hosting,
                        field,
                        _form_int(form, field, default)
                    )

            # -----------------------------------------
            # Boolean fields
            # -----------------------------------------
            boolean_fields = [
                'ssl_included',
                'backup_included',
                'renewal_enabled',
                'ssh_enabled',
            ]

            for field in boolean_fields:
                setattr(hosting, field, _form_bool(form.get(field)))

            # -----------------------------------------
            # Hosting dates
            # -----------------------------------------
            date_fields = [
                'purchase_date',
                'activation_date',
                'expiration_date',
                'next_renewal_date',
            ]

            for field in date_fields:
                if field in form:
                    setattr(
                        hosting,
                        field,
                        _parse_form_date(form.get(field))
                    )

            # -----------------------------------------
            # Existing domains: update or delete
            # -----------------------------------------
            domain_ids = form.getlist('domain_id[]')
            deleted_domain_ids = set(form.getlist('delete_domain[]'))

            existing_domains = {
                str(domain.id): domain
                for domain in hosting.domains
            }

            for domain_id in domain_ids:
                domain = existing_domains.get(str(domain_id))

                # Never modify a domain belonging to another hosting.
                if not domain:
                    raise ValueError(
                        'یکی از دامنه‌های ارسالی متعلق به این هاست نیست.'
                    )

                if str(domain.id) in deleted_domain_ids:
                    db.session.delete(domain)
                    continue

                # Locate corresponding form-array index.
                index = domain_ids.index(domain_id)

                def existing_value(field):
                    values = form.getlist(field)
                    return values[index] if index < len(values) else ''

                domain.domain_name = existing_value(
                    'domain_name[]'
                ).strip()

                domain.domain_type = existing_value(
                    'domain_type[]'
                ).strip()

                if not domain.domain_name or not domain.domain_type:
                    raise ValueError(
                        'نام و نوع دامنه الزامی است.'
                    )

                domain.registrar = existing_value(
                    'registrar[]'
                ).strip() or None

                domain.domain_owner = existing_value(
                    'domain_owner[]'
                ).strip() or None

                domain.nic_handle = existing_value(
                    'nic_handle[]'
                ).strip() or None

                domain.registration_date = _parse_form_date(
                    existing_value('registration_date[]')
                )

                domain.expiration_date = _parse_form_date(
                    existing_value('domain_expiration_date[]')
                )

                domain.status = existing_value(
                    'domain_status[]'
                ).strip() or 'Active'

                domain.nameserver_1 = existing_value(
                    'nameserver_1[]'
                ).strip() or None

                domain.nameserver_2 = existing_value(
                    'nameserver_2[]'
                ).strip() or None

                domain.dns_notes = existing_value(
                    'dns_notes[]'
                ) or None

                domain.auto_renewal = _form_bool(
                    form.get(f'auto_renewal_{domain.id}')
                )

            # -----------------------------------------
            # New domains
            # -----------------------------------------
            new_domain_names = form.getlist('new_domain_name[]')
            new_domain_types = form.getlist('new_domain_type[]')

            new_fields = [
                'new_registrar[]',
                'new_domain_owner[]',
                'new_nic_handle[]',
                'new_registration_date[]',
                'new_domain_expiration_date[]',
                'new_domain_status[]',
                'new_nameserver_1[]',
                'new_nameserver_2[]',
                'new_dns_notes[]',
                'new_auto_renewal[]',
            ]

            new_values = {
                field: form.getlist(field)
                for field in new_fields
            }

            for index, name in enumerate(new_domain_names):
                name = name.strip()

                if not name:
                    continue

                def new_value(field):
                    values = new_values[field]
                    return values[index] if index < len(values) else ''

                domain_type = (
                    new_domain_types[index].strip()
                    if index < len(new_domain_types)
                    else ''
                )

                if not domain_type:
                    raise ValueError(
                        f'نوع دامنه {name} مشخص نشده است.'
                    )

                allowed_types = {
                    'ir', 'com', 'net', 'org', 'de', 'io', 'other'
                }

                if domain_type not in allowed_types:
                    raise ValueError(
                        f'نوع دامنه {domain_type} معتبر نیست.'
                    )

                new_domain = Domain(
                    hosting=hosting,
                    domain_name=name,
                    domain_type=domain_type,
                    registrar=new_value('new_registrar[]').strip() or None,
                    domain_owner=new_value('new_domain_owner[]').strip() or None,
                    nic_handle=new_value('new_nic_handle[]').strip() or None,
                    registration_date=_parse_form_date(
                        new_value('new_registration_date[]')
                    ),
                    expiration_date=_parse_form_date(
                        new_value('new_domain_expiration_date[]')
                    ),
                    status=new_value('new_domain_status[]').strip() or 'Active',
                    nameserver_1=new_value('new_nameserver_1[]').strip() or None,
                    nameserver_2=new_value('new_nameserver_2[]').strip() or None,
                    dns_notes=new_value('new_dns_notes[]') or None,
                    auto_renewal=_form_bool(
                        new_value('new_auto_renewal[]')
                    ),
                )

                db.session.add(new_domain)

            # -----------------------------------------
            # Save
            # -----------------------------------------
            db.session.commit()

            flash(
                'اطلاعات هاستینگ و دامنه‌ها با موفقیت بروزرسانی شدند.',
                'success'
            )

            return redirect(
                url_for('admin.hosting_detail', shop_id=hosting.shop_id)
            )

        except ValueError as error:
            db.session.rollback()
            flash(str(error), 'error')

        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                'Failed to update hosting account %s',
                hosting_id
            )
            flash(
                'هنگام بروزرسانی اطلاعات خطایی رخ داد. لطفاً لاگ برنامه را بررسی کنید.',
                'error'
            )

    # Reload after rollback to ensure the template receives fresh data.
    hosting = HostingAccount.query.get_or_404(hosting_id)

    return render_template(
        'admin/hosting/edit.html',
        title='Edit Hosting Account',
        hosting=hosting,
        shops=shops,
        shop=hosting.shop,
    )

@admin.route('/backups')
@login_required
@require_role('ADMIN', 'SUPER ADMIN', 'DEVELOPER')
def backups_list():
    """List and filter backups."""

    from app.services.backup_service import get_all_backups

    filters = {}

    status = request.args.get('status', '').strip()
    shop_id = request.args.get('shop_id', '').strip()

    if status:
        filters['status'] = status

    if shop_id:
        try:
            shop_id = int(shop_id)

            if shop_id > 0:
                filters['shop_id'] = shop_id

        except ValueError:
            flash('شناسه فروشگاه نامعتبر است.', 'danger')
            return redirect(url_for('admin.backups_list'))

    backups, pagination = get_all_backups(filters=filters)

    return render_template(
        'admin/backups/index.html',
        title='Backups',
        backups=backups,
        pagination=pagination,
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