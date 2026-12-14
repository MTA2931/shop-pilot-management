"""Shop model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class Shop(db.Model):
    """Registered ShopPilot store."""
    __tablename__ = 'shops'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    website_url = db.Column(db.String(255))
    admin_panel_url = db.Column(db.String(255))
    owner_name = db.Column(db.String(100))
    owner_email = db.Column(db.String(120))
    installation_date = db.Column(db.DateTime(timezone=True))
    installed_version = db.Column(db.String(50))
    status = db.Column(db.String(20), default='Active', nullable=False, index=True)
    description = db.Column(db.Text)
    internal_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    hosting_account = db.relationship('HostingAccount', backref='shop', uselist=False, cascade='all, delete-orphan')
    backup_records = db.relationship('Backup', backref='shop', lazy='dynamic')
    activity_logs = db.relationship('ActivityLog', backref='shop', lazy='dynamic')
    store_requests = db.relationship('StoreRequest', backref='shop', lazy='dynamic')

    def __repr__(self):
        return f'<Shop {self.name} ({self.status})>'

    @property
    def is_active(self):
        return self.status == 'Active'

    @property
    def is_inactive(self):
        return self.status == 'Inactive'

    @property
    def is_maintenance(self):
        return self.status == 'Maintenance'

    @property
    def is_suspended(self):
        return self.status == 'Suspended'

    @property
    def is_archived(self):
        return self.status == 'Archived'

    @property
    def hosting(self):
        """Return associated hosting account or None."""
        return self.hosting_account

    def activate(self):
        """Activate the shop."""
        self.status = 'Active'
        self.updated_at = datetime.now(timezone.utc)
        db.session.add(self)

    def deactivate(self):
        """Deactivate the shop."""
        self.status = 'Inactive'
        self.updated_at = datetime.now(timezone.utc)
        db.session.add(self)

    def suspend(self):
        """Suspend the shop."""
        self.status = 'Suspended'
        self.updated_at = datetime.now(timezone.utc)
        db.session.add(self)

    def archive(self):
        """Archive the shop."""
        self.status = 'Archived'
        self.updated_at = datetime.now(timezone.utc)
        db.session.add(self)