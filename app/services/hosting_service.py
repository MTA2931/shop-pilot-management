"""Hosting service for ShopPilot Management business logic."""
from app import db
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.activity_log import ActivityLog
import flask
import urllib.request
import socket
import ssl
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