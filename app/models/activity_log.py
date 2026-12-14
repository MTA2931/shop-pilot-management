"""Activity log model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class ActivityLog(db.Model):
    """Application activity log."""
    __tablename__ = 'activity_logs'

    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False)
    target_type = db.Column(db.String(50), nullable=False)  # shop, hosting, backup, store_request, administrator
    target_id = db.Column(db.Integer, nullable=True, index=True)
    description = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    actor = db.relationship('User', backref='activity_logs', lazy='select')

    def __repr__(self):
        return f'<Activity {self.action} - {self.target_type} {self.target_id}>'

    @property
    def formatted_timestamp(self):
        """Return formatted timestamp."""
        return self.timestamp.strftime('%Y-%m-%d %H:%M:%S')