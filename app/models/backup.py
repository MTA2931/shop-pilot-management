"""Backup model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class Backup(db.Model):
    """Backup record for a shop or hosting account."""
    __tablename__ = 'backups'

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('shops.id'), nullable=True, index=True)
    hosting_account_id = db.Column(db.Integer, db.ForeignKey('hosting_accounts.id'), nullable=True, index=True)
    backup_type = db.Column(db.String(20), nullable=False)  # manual, automatic, remote
    backup_status = db.Column(db.String(20), nullable=False)  # pending, in_progress, completed, failed
    backup_date = db.Column(db.DateTime(timezone=True), nullable=False)
    backup_file_location = db.Column(db.String(500))
    backup_size = db.Column(db.Float, default=0.0)  # in GB
    error_details = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships - use back_populates for explicit bidirectional control
    shop = db.relationship('Shop', back_populates='backups', lazy='select')
    hosting_account = db.relationship('HostingAccount', back_populates='backups', lazy='select')

    def __repr__(self):
        return f'<Backup {self.backup_type} - {self.backup_status} ({self.shop_id or self.hosting_account_id})>'

    @property
    def is_pending(self):
        return self.backup_status == 'pending'

    @property
    def is_in_progress(self):
        return self.backup_status == 'in_progress'

    @property
    def is_completed(self):
        return self.backup_status == 'completed'

    @property
    def is_failed(self):
        return self.backup_status == 'failed'

    @property
    def backup_type_label(self):
        """Return human-readable backup type."""
        labels = {
            'manual': 'Manual',
            'automatic': 'Automatic',
            'remote': 'Remote',
        }
        return labels.get(self.backup_type, self.backup_type)

    @property
    def backup_status_label(self):
        """Return human-readable backup status."""
        labels = {
            'pending': 'Pending',
            'in_progress': 'In Progress',
            'completed': 'Completed',
            'failed': 'Failed',
        }
        return labels.get(self.backup_status, self.backup_status)