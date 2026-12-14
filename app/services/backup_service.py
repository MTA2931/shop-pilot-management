"""Backup management service for ShopPilot Management."""
from datetime import datetime, timezone
from flask import current_app
from app.extensions import db
from app.models.backup import Backup


def create_backup(shop_id=None, hosting_account_id=None, backup_type="manual"):
    """Create a new backup record."""
    try:
        # Validate store relationship
        shop = None
        hosting = None
        if shop_id:
            from models.shop import Shop
            shop = Shop.query.get(shop_id)
        if hosting_account_id:
            from models.hosting import HostingAccount
            hosting = HostingAccount.query.get(hosting_account_id)
        
        backup = Backup(
            shop_id=shop_id if shop else None,
            hosting_account_id=hosting_account_id if hosting else None,
            backup_type=backup_type,
            backup_status="pending",
            backup_date=datetime.now(timezone.utc),
        )
        db.session.add(backup)
        db.session.commit()
        return backup
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to create backup: {str(e)}")
        raise


def get_backups_paginated(page=1, per_page=20, filters=None):
    """Retrieve backups with pagination and filtering."""
    try:
        query = Backup.query
        if filters:
            if filters.get("shop_id"):
                query = query.filter(Backup.shop_id == int(filters["shop_id"]))
            if filters.get("hosting_account_id"):
                query = query.filter(Backup.hosting_account_id == int(filters["hosting_account_id"]))
            if filters.get("backup_type"):
                query = query.filter(Backup.backup_type == filters["backup_type"])
            if filters.get("backup_status"):
                query = query.filter(Backup.backup_status == filters["backup_status"])
            if filters.get("date_from"):
                try:
                    from_date = datetime.fromisoformat(filters["date_from"])
                    query = query.filter(Backup.backup_date >= from_date)
                except (ValueError, TypeError):
                    pass
            if filters.get("date_to"):
                try:
                    to_date = datetime.fromisoformat(filters["date_to"])
                    query = query.filter(Backup.backup_date <= to_date)
                except (ValueError, TypeError):
                    pass
        query = query.order_by(Backup.backup_date.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve backups: {str(e)}")
        raise


def get_backup(backup_id):
    """Retrieve a specific backup by ID."""
    try:
        backup = Backup.query.get_or_404(backup_id)
        return backup
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve backup {backup_id}: {str(e)}")
        raise


def update_backup_status(backup_id, status, error_details=None):
    """Update backup status."""
    try:
        backup = Backup.query.get_or_404(backup_id)
        backup.backup_status = status
        if error_details:
            backup.error_details = error_details
        # Only mark as completed if explicitly verified
        if status == "completed":
            backup.backup_date = datetime.now(timezone.utc)
        db.session.add(backup)
        db.session.commit()
        return backup
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to update backup {backup_id}: {str(e)}")
        raise


def get_completed_backups_paginated(page=1, per_page=20, filters=None):
    """Retrieve completed backups with pagination."""
    try:
        query = Backup.filter(Backup.backup_status == "completed")
        if filters:
            if filters.get("shop_id"):
                query = query.filter(Backup.shop_id == int(filters["shop_id"]))
            if filters.get("date_from"):
                try:
                    from_date = datetime.fromisoformat(filters["date_from"])
                    query = query.filter(Backup.backup_date >= from_date)
                except (ValueError, TypeError):
                    pass
            if filters.get("date_to"):
                try:
                    to_date = datetime.fromisoformat(filters["date_to"])
                    query = query.filter(Backup.backup_date <= to_date)
                except (ValueError, TypeError):
                    pass
        query = query.order_by(Backup.backup_date.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve completed backups: {str(e)}")
        raise