
"""Store request management service for ShopPilot Management."""

from flask import current_app, request, has_request_context

from app.extensions import db
from app.models.store_request import StoreRequest
from app.models.activity_log import ActivityLog


VALID_STATUSES = {
    "Pending",
    "Under Review",
    "Approved",
    "Rejected",
    "Completed",
}


def _get_client_ip():
    """Get the current client's IP address safely."""
    if has_request_context():
        return request.remote_addr
    return None


def _record_activity(
    action,
    target_type,
    target_id,
    description,
    actor_id=None,
):
    """Record an activity log entry."""
    log = ActivityLog(
        actor_id=actor_id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        description=description,
        ip_address=_get_client_ip(),
    )

    db.session.add(log)


def submit_store_request(form_data):
    """Submit a new store request from a public visitor."""

    try:
        required_fields = [
            "full_name",
            "email",
            "desired_store_name",
        ]

        for field in required_fields:
            value = form_data.get(field)

            if not value or not str(value).strip():
                raise ValueError(f"Missing required field: {field}")

        email = form_data["email"].strip().lower()

        existing = StoreRequest.query.filter_by(
            email=email
        ).first()

        if existing:
            raise ValueError(
                "A store request already exists for this email address"
            )

        store_request = StoreRequest(
            full_name=form_data["full_name"].strip(),
            email=email,
            phone_number=form_data.get("phone_number"),
            desired_store_name=form_data["desired_store_name"].strip(),
            business_category=form_data.get("business_category"),
            description=form_data.get("description"),
            additional_notes=form_data.get("additional_notes"),
            status="Pending",
        )

        db.session.add(store_request)
        db.session.flush()

        _record_activity(
            action="create_store_request",
            target_type="store_request",
            target_id=store_request.id,
            description=f"New store request from {store_request.email}",
        )

        db.session.commit()

        return store_request

    except Exception as e:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to submit store request: %s", str(e)
        )
        raise


def get_all_requests(page=None, per_page=None, filters=None):
    """
    Retrieve all store requests.

    Without pagination:
        Returns a list of StoreRequest objects.

    With pagination:
        Returns (items, pagination).
    """

    try:
        query = StoreRequest.query

        if filters:
            status = filters.get("status")
            search = filters.get("search")

            if status:
                query = query.filter(
                    StoreRequest.status == status
                )

            if search:
                search_term = f"%{search.strip()}%"

                query = query.filter(
                    db.or_(
                        StoreRequest.full_name.ilike(search_term),
                        StoreRequest.email.ilike(search_term),
                        StoreRequest.desired_store_name.ilike(search_term),
                    )
                )

        query = query.order_by(
            StoreRequest.created_at.desc()
        )

        if page is not None:
            pagination = query.paginate(
                page=page,
                per_page=per_page or 20,
                error_out=False,
            )

            return pagination.items, pagination

        return query.all()

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve store requests"
        )
        raise


def get_all_requests_paginated(page=1, per_page=20, filters=None):
    """Retrieve store requests with pagination."""

    return get_all_requests(
        page=page,
        per_page=per_page,
        filters=filters,
    )


def get_request_by_id(request_id):
    """Retrieve a store request by ID."""

    try:
        return db.get_or_404(StoreRequest, request_id)

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve request %s", request_id
        )
        raise


def update_request_status(
    request_id,
    status,
    admin_user=None,
    notes=None,
):
    """Update request status with administrative notes."""

    try:
        if status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status. Must be one of: "
                f"{', '.join(sorted(VALID_STATUSES))}"
            )

        store_request = db.get_or_404(
            StoreRequest,
            request_id,
        )

        old_status = store_request.status

        store_request.status = status

        _record_activity(
            action="update_request_status",
            target_type="store_request",
            target_id=store_request.id,
            description=(
                f"Request status changed from {old_status} "
                f"to {status}: {notes or ''}"
            ),
            actor_id=admin_user.id if admin_user else None,
        )

        db.session.commit()

        return store_request

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to update request status %s",
            request_id,
        )
        raise


def get_requests_by_status(status, page=1, per_page=20):
    """Retrieve requests filtered by status with pagination."""

    try:
        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid request status: {status}")

        query = StoreRequest.query.filter(
            StoreRequest.status == status
        )

        query = query.order_by(
            StoreRequest.created_at.desc()
        )

        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,
        )

        return pagination.items, pagination

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve requests by status: %s",
            status,
        )
        raise
