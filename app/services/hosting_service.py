"""Hosting service for ShopPilot Management business logic."""
from app.extensions import db
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.domain import Domain
from app.models.activity_log import ActivityLog
import flask
import urllib.request
import socket
import ssl
import json
from datetime import datetime, timezone
from app.services.authorization_service import can_manage_hosting
from datetime import datetime, timezone


def get_hosting_by_shop(shop_id):
    """Get hosting account for a specific shop."""
    return HostingAccount.query.filter_by(shop_id=shop_id).first()


def create_hosting_for_shop(shop_id, form_data, admin_user):
    """Create hosting account associated with a shop."""
    shop = Shop.query.get_or_404(shop_id)

    # Check if hosting already exists
    if HostingAccount.query.filter_by(shop_id=shop_id).first():
        raise ValueError('A hosting account already exists for this shop.')

    hosting = HostingAccount(
        shop_id=shop_id,
        hosting_provider=form_data.get('hosting_provider'),
        hosting_type=form_data.get('hosting_type'),
        hosting_domain=form_data.get('hosting_domain'),
        control_panel_url=form_data.get('control_panel_url'),
        hosting_expiration_date=form_data.get('hosting_expiration_date'),
        ssl_status=form_data.get('ssl_status', 'Unknown'),
    )
    db.session.add(hosting)
    db.session.commit()

    # Record activity
    try:
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='update_hosting',
            target_type='hosting',
            target_id=hosting.id,
            description=f'Hosting information added for {shop.name}',
            ip_address=ip,
        )
        db.session.add(log)
    except Exception:
        pass

    db.session.commit()
    return hosting


def create_hosting(form_data, admin_user):
    """Create a hosting account with optional domain information."""

    from datetime import datetime

    def parse_date(value):
        value = (value or '').strip()
        if not value:
            return None
        return datetime.strptime(value, '%Y-%m-%d')

    def parse_int(value, default=None):
        value = (value or '').strip()
        return int(value) if value else default

    shop_id = parse_int(form_data.get('shop_id'))

    if not shop_id:
        raise ValueError('لطفاً یک فروشگاه انتخاب کنید.')

    shop = Shop.query.get(shop_id)

    if not shop:
        raise ValueError('فروشگاه انتخاب‌شده وجود ندارد.')

    if HostingAccount.query.filter_by(shop_id=shop_id).first():
        raise ValueError('این فروشگاه قبلاً هاستینگ ثبت‌شده دارد.')

    required_fields = [
        'hosting_name',
        'hosting_provider',
        'hosting_type',
        'server_operating_system',
    ]

    for field in required_fields:
        if not (form_data.get(field) or '').strip():
            raise ValueError(f'فیلد {field} الزامی است.')

    hosting_fields = [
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
        'additional_features_notes',
        'payment_notes',
        'access_notes',
        'hosting_notes',
    ]

    data = {
        field: (form_data.get(field) or '').strip() or None
        for field in hosting_fields
    }

    hosting = HostingAccount(
        shop_id=shop_id,
        **data,
        disk_space_gb=parse_int(form_data.get('disk_space_gb'), 0),
        bandwidth_gb=parse_int(form_data.get('bandwidth_gb'), 0),
        ram_gb=parse_int(form_data.get('ram_gb'), 0),
        cpu_cores=parse_int(form_data.get('cpu_cores'), 1),
        websites_allowed=parse_int(form_data.get('websites_allowed'), 1),
        databases_allowed=parse_int(form_data.get('databases_allowed'), 1),
        email_accounts_allowed=parse_int(
            form_data.get('email_accounts_allowed'), 1
        ),
        daily_traffic_limit_gb=parse_int(
            form_data.get('daily_traffic_limit_gb')
        ),
        price=parse_int(form_data.get('price')),
        ssl_included='ssl_included' in form_data,
        backup_included='backup_included' in form_data,
        renewal_enabled='renewal_enabled' in form_data,
        ssh_enabled='ssh_enabled' in form_data,
        purchase_date=parse_date(form_data.get('purchase_date')),
        activation_date=parse_date(form_data.get('activation_date')),
        expiration_date=parse_date(form_data.get('expiration_date')),
        next_renewal_date=parse_date(
            form_data.get('next_renewal_date')
        ),
    )

    domain_name = (form_data.get('domain_name') or '').strip()
    domain_type = (form_data.get('domain_type') or '').strip()

    if domain_name:
        allowed_types = {
            'ir', 'com', 'net', 'org', 'de', 'io', 'other'
        }

        if domain_type not in allowed_types:
            raise ValueError('نوع دامنه معتبر نیست.')

        domain = Domain(
            domain_name=domain_name,
            domain_type=domain_type,
            registrar=form_data.get('registrar') or None,
            domain_owner=form_data.get('domain_owner') or None,
            nic_handle=form_data.get('nic_handle') or None,
            registration_date=parse_date(
                form_data.get('registration_date')
            ),
            expiration_date=parse_date(
                form_data.get('domain_expiration_date')
            ),
            status=form_data.get('domain_status') or 'Active',
            nameserver_1=form_data.get('nameserver_1') or None,
            nameserver_2=form_data.get('nameserver_2') or None,
            dns_notes=form_data.get('dns_notes') or None,
            auto_renewal='auto_renewal' in form_data,
        )

        hosting.domains.append(domain)

    try:
        db.session.add(hosting)
        db.session.flush()

        log = ActivityLog(
            actor_id=admin_user.id,
            action='create_hosting',
            target_type='hosting',
            target_id=hosting.id,
            description=f'Hosting created for {shop.name}',
            ip_address=(
                flask.request.remote_addr
                if flask.has_request_context()
                else None
            ),
        )

        db.session.add(log)
        db.session.commit()

        return hosting

    except Exception:
        db.session.rollback()
        raise

def update_hosting(shop_id, form_data, admin_user):
    """Update hosting account for a shop."""
    shop = Shop.query.get_or_404(shop_id)
    hosting = HostingAccount.query.filter_by(shop_id=shop_id).first()

    if not hosting:
        return create_hosting_for_shop(shop_id, form_data, admin_user)

    # Update fields
    hosting.hosting_provider = form_data.get('hosting_provider', hosting.hosting_provider)
    hosting.hosting_type = form_data.get('hosting_type', hosting.hosting_type)
    hosting.hosting_domain = form_data.get('hosting_domain', hosting.hosting_domain)
    hosting.control_panel_url = form_data.get('control_panel_url', hosting.control_panel_url)
    hosting.hosting_expiration_date = form_data.get('hosting_expiration_date', hosting.hosting_expiration_date)
    hosting.ssl_status = form_data.get('ssl_status', hosting.ssl_status)
    hosting.hosting_notes = form_data.get('hosting_notes', hosting.hosting_notes)

    db.session.add(hosting)

    # Record activity
    try:
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='update_hosting',
            target_type='hosting',
            target_id=hosting.id,
            description=f'Hosting information updated for {shop.name}',
            ip_address=ip,
        )
        db.session.add(log)
    except Exception:
        pass

    db.session.commit()
    return hosting


def check_website_availability(shop_id, timeout=30):
    """
    Check website availability for a shop's hosting domain.
    Returns dict with availability status and details.
    """
    hosting = HostingAccount.query.filter_by(shop_id=shop_id).first()
    if not hosting or not hosting.hosting_domain:
        return {
            'success': False,
            'status': 'unreachable',
            'error': 'No hosting domain configured for this shop.',
        }

    domain = hosting.hosting_domain

    try:
        parsed = urllib.request.urlparse(f'http://{domain}')
        hostname = parsed.hostname

        if not hostname:
            return {
                'success': False,
                'status': 'unreachable',
                'error': 'Invalid domain format.',
            }

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        response = urllib.request.urlopen(
            f'http://{domain}',
            timeout=timeout,
            context=context,
        )

        result = {
            'success': True,
            'status': 'online',
            'http_status': response.getcode(),
        }
        response.close()

        # Update hosting record
        hosting.last_availability_check = datetime.now(timezone.utc)
        hosting.current_health_status = 'online'
        db.session.add(hosting)

        # Record activity
        try:
            log = ActivityLog(
                actor_id=None,
                action='health_check',
                target_type='hosting',
                target_id=hosting.id,
                description=f'Website availability check: {domain} - online',
            )
            db.session.add(log)
        except Exception:
            pass

        db.session.commit()
        return result

    except urllib.error.HTTPError as e:
        result = {
            'success': True,
            'status': 'online',
            'http_status': e.code,
        }
        # Update hosting record
        hosting.last_availability_check = datetime.now(timezone.utc)
        hosting.current_health_status = 'online'
        db.session.add(hosting)
        db.session.commit()
        return result

    except (urllib.error.URLError, socket.timeout, ssl.SSLError) as e:
        result = {
            'success': False,
            'status': 'unreachable',
            'error': str(e),
        }
        # Update hosting record
        hosting.last_availability_check = datetime.now(timezone.utc)
        hosting.current_health_status = 'offline'
        db.session.add(hosting)

        # Record activity
        try:
            log = ActivityLog(
                actor_id=None,
                action='health_check',
                target_type='hosting',
                target_id=hosting.id,
                description=f'Website availability check: {domain} - unreachable',
            )
            db.session.add(log)
        except Exception:
            pass

        db.session.commit()
        return result

    except Exception as e:
        result = {
            'success': False,
            'status': 'unknown',
            'error': f'Check error: {str(e)}',
        }
        # Update hosting record - set to unreachable on error
        try:
            hosting.last_availability_check = datetime.now(timezone.utc)
            hosting.current_health_status = 'unreachable'
            db.session.add(hosting)
            db.session.commit()
        except Exception:
            pass
        return result


def check_all_websites_availability(timeout=30):
    """
    Check website availability for all shops.
    Returns dict with results per shop.
    """
    shops = Shop.query.all()
    results = {}

    for shop in shops:
        result = check_website_availability(shop.id, timeout)
        results[shop.id] = {
            'shop_name': shop.name,
            'result': result,
        }

    return results