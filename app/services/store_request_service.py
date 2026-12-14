"""Store request management service for ShopPilot Management."""
from flask import current_app
from app.extensions import db
from app.models.store_request import StoreRequest
from app.models.activity_log import ActivityLog
from app.models.shop import Shop


def submit_store_request(form_data):
    """Submit a new store request from a public visitor."""
    try:
        # Validate required fields
        required = ["full_name", "email", "desired_store_name"]
        for field in required:
            if not form_data.get(field):
                raise ValueError(f"Missing required field: {field}")
        
        # Check for duplicate request
        existing = StoreRequest.query.filter_by(email=form_data["email"]).first()
        if existing:
            raise ValueError("A store request already exists for this email address")
        
        request = StoreRequest(
            full_name=form_data["full_name"],
            email=form_data["email"],
            phone_number=form_data.get("phone_number"),
            desired_store_name=form_data["desired_store_name"],
            business_category=form_data.get("business_category"),
            description=form_data.get("description"),
            additional_notes=form_data.get("additional_notes"),
            status="Pending",
        )
        db.session.add(request)
        
        # Record activity
        try:
            ip = current_app.request.remote_addr if current_app and current_app.has_request_context() else None
            log = ActivityLog(
                actor_id=None,
                action="create_store_request",
                target_type="store_request",
                target_id=request.id,
                description=f"New store request from {request.email}",
                ip_address=ip,
            )
            db.session.add(log)
        except Exception:
            pass
        
        db.session.commit()
        return request
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to submit store request: {str(e)}")
        raise


def get_all_requests_paginated(page=1, per_page=20, filters=None):
    """Retrieve all store requests with pagination and filtering."""
    try:
        query = StoreRequest.query
        if filters:
            if filters.get("status"):
                query = query.filter(StoreRequest.status == filters["status"])
            if filters.get("search"):
                search = f"%{filters['search']}%"
                query = query.filter(
                    StoreRequest.full_name.ilike(search) |
                    StoreRequest.email.ilike(search) |
                    StoreRequest.desired_store_name.ilike(search)
                )
        query = query.order_by(StoreRequest.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve store requests: {str(e)}")
        raise


def get_request_by_id(request_id):
    """Retrieve a store request by ID."""
    try:
        request = StoreRequest.query.get_or_404(request_id)
        return request
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve request {request_id}: {str(e)}")
        raise


def update_request_status(request_id, status, admin_user=None, notes=None):
    """Update request status with administrative notes."""
    try:
        request = StoreRequest.query.get_or_404(request_id)
        
        # Validate status
        valid_statuses = ["Pending", "Under Review", "Approved", "Rejected", "Completed"]
        if status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        old_status = request.status
        request.status = status
        
        # Record status change in activity log
        try:
            ip = current_app.request.remote_addr if current_app and current_app.has_request_context() else None
            log = ActivityLog(
                actor_id=admin_user.id if admin_user else None,
                action="update_request_status",
                target_type="store_request",
                target_id=request.id,
                description=f"Request status changed from {old_status} to {status}: {notes or ''}",
                ip_address=ip,
            )
            db.session.add(log)
        except Exception:
            pass
        
        db.session.commit()
        return request
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to update request status {request_id}: {str(e)}")
        raise


def get_requests_by_status(status, page=1, per_page=20):
    """Retrieve requests by status."""
    try:
        query = StoreRequest.filter(StoreRequest.status == status)
        query = query.order_by(StoreRequest.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve requests by status {status}: {str(e)}")
        raise