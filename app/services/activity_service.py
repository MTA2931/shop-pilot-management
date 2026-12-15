"""Activity logging service for ShopPilot Management."""
from datetime import datetime, timezone
from flask import current_app
from app.extensions import db
from app.models.activity_log import ActivityLog


def create_activity(actor_id, action, target_type, target_id, description, ip_address=None):
    """Create a new activity log entry."""
    try:
        safe_description = description
        if ip_address and len(ip_address) > 45:
            ip_address = ip_address[:45]
        log = ActivityLog(
            actor_id=actor_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            description=safe_description,
            ip_address=ip_address,
        )
        db.session.add(log)
        db.session.commit()
        return log
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to create activity log: {str(e)}")
        raise


def get_activities_paginated(page=1, per_page=20, filters=None):
    """Retrieve activities with pagination and filtering."""
    try:
        query = ActivityLog.query
        if filters:
            if filters.get("action"):
                query = query.filter(ActivityLog.action.ilike(f"%{filters['action']}%"))
            if filters.get("target_type"):
                query = query.filter(ActivityLog.target_type.ilike(f"%{filters['target_type']}%"))
            if filters.get("date_from"):
                try:
                    from_date = datetime.fromisoformat(filters["date_from"])
                    query = query.filter(ActivityLog.timestamp >= from_date)
                except (ValueError, TypeError):
                    pass
            if filters.get("date_to"):
                try:
                    to_date = datetime.fromisoformat(filters["date_to"])
                    query = query.filter(ActivityLog.timestamp <= to_date)
                except (ValueError, TypeError):
                    pass
            if filters.get("actor_id"):
                query = query.filter(ActivityLog.actor_id == int(filters["actor_id"]))
        query = query.order_by(ActivityLog.timestamp.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve activities: {str(e)}")
        raise


def get_activities_by_actor(actor_id, page=1, per_page=20):
    """Retrieve activities for a specific administrator."""
    try:
        query = ActivityLog.query.filter(ActivityLog.actor_id == actor_id)
        query = query.order_by(ActivityLog.timestamp.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve activities for actor {actor_id}: {str(e)}")
        raise


def get_activities_by_target(target_type, target_id, page=1, per_page=20):
    """Retrieve activities for a specific store or hosting."""
    try:
        query = ActivityLog.query.filter(ActivityLog.target_type == target_type, ActivityLog.target_id == target_id)
        query = query.order_by(ActivityLog.timestamp.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve activities for target {target_type}/{target_id}: {str(e)}")
        raise

def get_recent_activities(page=1, per_page=20):
    """Retrieve recent activities with pagination."""
    try:
        query = ActivityLog.query.order_by(
            ActivityLog.timestamp.desc()
        )

        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        return pagination.items, pagination

    except Exception as e:
        current_app.logger.error(
            f"Failed to retrieve recent activities: {str(e)}"
        )
        raise
