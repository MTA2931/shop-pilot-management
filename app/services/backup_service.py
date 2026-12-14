
"""Backup management service for ShopPilot Management."""

from datetime import datetime, timezone

from flask import current_app

from app.extensions import db
from app.models.backup import Backup


def create_backup(
    shop_id=None,
    hosting_account_id=None,
    backup_type="manual",
):
    """Create a new backup record."""

    try:
        shop = None
        hosting = None

        if shop_id is not None:
            from app.models.shop import Shop

            shop = Shop.query.get(shop_id)

        if hosting_account_id is not None:
            from app.models.hosting import HostingAccount

            hosting = HostingAccount.query.get(hosting_account_id)

        backup = Backup(
            shop_id=shop.id if shop else None,
            hosting_account_id=hosting.id if hosting else None,
            backup_type=backup_type,
            backup_status="pending",
            backup_date=datetime.now(timezone.utc),
        )

        db.session.add(backup)
        db.session.commit()

        return backup

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to create backup")
        raise


def _apply_backup_filters(query, filters=None):
    """Apply supported filters to a backup query."""

    if not filters:
        return query

    shop_id = filters.get("shop_id")

    if shop_id:
        try:
            query = query.filter(
                Backup.shop_id == int(shop_id)
            )
        except (ValueError, TypeError):
            pass

    hosting_account_id = filters.get("hosting_account_id")

    if hosting_account_id:
        try:
            query = query.filter(
                Backup.hosting_account_id == int(hosting_account_id)
            )
        except (ValueError, TypeError):
            pass

    backup_type = filters.get("backup_type")

    if backup_type:
        query = query.filter(
            Backup.backup_type == backup_type
        )

    # Support both names used by different routes.
    backup_status = (
        filters.get("backup_status")
        or filters.get("status")
    )

    if backup_status:
        query = query.filter(
            Backup.backup_status == backup_status
        )

    date_from = filters.get("date_from")

    if date_from:
        try:
            from_date = datetime.fromisoformat(date_from)

            query = query.filter(
                Backup.backup_date >= from_date
            )
        except (ValueError, TypeError):
            pass

    date_to = filters.get("date_to")

    if date_to:
        try:
            to_date = datetime.fromisoformat(date_to)

            query = query.filter(
                Backup.backup_date <= to_date
            )
        except (ValueError, TypeError):
            pass

    return query


def get_all_backups(filters=None, page=1, per_page=20):
    """
    Retrieve all backups with optional filtering and pagination.

    Returns:
        tuple: (backups, pagination)
    """

    try:
        query = Backup.query

        query = _apply_backup_filters(
            query,
            filters,
        )

        query = query.order_by(
            Backup.backup_date.desc()
        )

        pagination = query.paginate(
            page=max(1, page),
            per_page=max(1, per_page),
            error_out=False,
        )

        return pagination.items, pagination

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve backups"
        )
        raise


def get_backups_paginated(page=1, per_page=20, filters=None):
    """Backward-compatible paginated backup retrieval."""

    return get_all_backups(
        filters=filters,
        page=page,
        per_page=per_page,
    )


def get_backup(backup_id):
    """Retrieve a specific backup by ID."""

    try:
        return Backup.query.get_or_404(backup_id)

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve backup %s",
            backup_id,
        )
        raise


def update_backup_status(
    backup_id,
    status,
    error_details=None,
):
    """Update backup status."""

    try:
        backup = Backup.query.get_or_404(backup_id)

        backup.backup_status = status

        if error_details is not None:
            backup.error_details = error_details

        if status == "completed":
            backup.backup_date = datetime.now(timezone.utc)

        db.session.commit()

        return backup

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Failed to update backup %s",
            backup_id,
        )
        raise


def get_completed_backups_paginated(
    page=1,
    per_page=20,
    filters=None,
):
    """Retrieve completed backups with pagination."""

    try:
        query = Backup.query.filter(
            Backup.backup_status == "completed"
        )

        query = _apply_backup_filters(
            query,
            filters,
        )

        query = query.order_by(
            Backup.backup_date.desc()
        )

        pagination = query.paginate(
            page=max(1, page),
            per_page=max(1, per_page),
            error_out=False,
        )

        return pagination.items, pagination

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve completed backups"
        )
        raise
