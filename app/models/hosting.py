"""Hosting account model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class HostingAccount(db.Model):
    """Hosting record associated with a registered shop."""
    __tablename__ = 'hosting_accounts'

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('shops.id'), nullable=False, unique=True, index=True)
    hosting_provider = db.Column(db.String(100), nullable=False)
    hosting_type = db.Column(db.String(50), nullable=False)  # shared, vps, dedicated, cloud
    hosting_domain = db.Column(db.String(255))
    control_panel_url = db.Column(db.String(255))
    hosting_expiration_date = db.Column(db.DateTime(timezone=True))
    ssl_status = db.Column(db.String(20), default='Unknown', nullable=False)  # valid, expired, unknown, invalid
    last_availability_check = db.Column(db.DateTime(timezone=True))
    current_health_status = db.Column(db.String(20), default='Unknown', nullable=False)  # online, offline, unreachable, unknown
    last_health_check = db.Column(db.DateTime(timezone=True))
    hosting_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    backup_records = db.relationship('Backup', backref='hosting_account', lazy='dynamic')
    activity_logs = db.relationship('ActivityLog', backref='hosting_account', lazy='dynamic')

    def __repr__(self):
        return f'<Hosting {self.hosting_provider} - {self.shop.name if self.shop else "unknown"}>'

    @property
    def is_online(self):
        return self.current_health_status == 'online'

    @property
    def is_offline(self):
        return self.current_health_status == 'offline'

    @property
    def is_unreachable(self):
        return self.current_health_status == 'unreachable'

    @property
    def is_unknown(self):
        return self.current_health_status == 'unknown'

    @property
    def days_until_expiration(self):
        """Calculate days until hosting expiration."""
        if self.hosting_expiration_date:
            from datetime import date
            delta = self.hosting_expiration_date.date() - date.today()
            return delta.days
        return None

    @property
    def days_until_expiration_status(self):
        """Get expiration status warning level."""
        days = self.days_until_expiration
        if days is None:
            return 'unknown'
        if days <= 7:
            return 'critical'
        if days <= 30:
            return 'warning'
        return 'ok'