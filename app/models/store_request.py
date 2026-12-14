"""Store request model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class StoreRequest(db.Model):
    """Store request submitted by visitors."""
    __tablename__ = 'store_requests'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(30))
    desired_store_name = db.Column(db.String(120))
    business_category = db.Column(db.String(100))
    description = db.Column(db.Text)
    additional_notes = db.Column(db.Text)
    status = db.Column(db.String(20), default='Pending', nullable=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    reviewed_at = db.Column(db.DateTime(timezone=True))

    def __repr__(self):
        return f'<StoreRequest {self.email} - {self.status}>'

    @property
    def is_pending(self):
        return self.status == 'Pending'

    @property
    def is_under_review(self):
        return self.status == 'Under Review'

    @property
    def is_approved(self):
        return self.status == 'Approved'

    @property
    def is_rejected(self):
        return self.status == 'Rejected'

    @property
    def is_completed(self):
        return self.status == 'Completed'

    @property
    def status_label(self):
        """Return human-readable status label."""
        labels = {
            'Pending': 'Pending',
            'Under Review': 'Under Review',
            'Approved': 'Approved',
            'Rejected': 'Rejected',
            'Completed': 'Completed',
        }
        return labels.get(self.status, self.status)

    def approve(self, admin_user):
        """Approve the store request."""
        self.status = 'Approved'
        self.reviewed_at = datetime.now(timezone.utc)
        db.session.add(self)

        # Record activity
        from app.models.activity_log import ActivityLog
        import flask
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='approve_store_request',
            target_type='store_request',
            target_id=self.id,
            description=f'Store request approved for {self.email}',
            ip_address=ip,
        )
        db.session.add(log)

    def reject(self, admin_user):
        """Reject the store request."""
        self.status = 'Rejected'
        self.reviewed_at = datetime.now(timezone.utc)
        db.session.add(self)

        # Record activity
        from app.models.activity_log import ActivityLog
        import flask
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='reject_store_request',
            target_type='store_request',
            target_id=self.id,
            description=f'Store request rejected for {self.email}',
            ip_address=ip,
        )
        db.session.add(log)