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