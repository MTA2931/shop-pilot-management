"""Hosting account model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class HostingAccount(db.Model):
    """Hosting record associated with a registered shop."""
    __tablename__ = 'hosting_accounts'

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('shops.id'), nullable=False, unique=True, index=True)
    shop = db.relationship('Shop', back_populates='hosting_account', lazy='select')

    # General Information
    hosting_name = db.Column(db.String(200), nullable=False)
    hosting_provider = db.Column(db.String(100), nullable=False)
    hosting_type = db.Column(db.String(50), nullable=False)  # shared, vps, dedicated, cloud, wordpress, reseller, other
    server_operating_system = db.Column(db.String(50), nullable=False)  # linux, windows_server, other
    server_location = db.Column(db.String(255))
    server_ip = db.Column(db.String(45))  # IPv4 or IPv6
    hostname = db.Column(db.String(255))
    
    # Control Panel
    control_panel = db.Column(db.String(50))  # cpanel, directadmin, plesk, cyberpanel, aapanel, custom, none
    control_panel_url = db.Column(db.String(255))

    # Hosting Package Details
    package_name = db.Column(db.String(200))
    disk_space_gb = db.Column(db.Integer, default=0)  # in GB
    bandwidth_gb = db.Column(db.Integer, default=0)  # in GB
    ram_gb = db.Column(db.Integer, default=0)  # in GB
    cpu_cores = db.Column(db.Integer, default=1)
    websites_allowed = db.Column(db.Integer, default=1)
    databases_allowed = db.Column(db.Integer, default=1)
    email_accounts_allowed = db.Column(db.Integer, default=1)
    ssl_included = db.Column(db.Boolean, default=False)
    backup_included = db.Column(db.Boolean, default=False)
    daily_traffic_limit_gb = db.Column(db.Integer)  # optional
    additional_features_notes = db.Column(db.Text)

    # Domain Information
    primary_domain = db.Column(db.String(255))

    # Hosting Subscription and Billing
    purchase_date = db.Column(db.DateTime(timezone=True))
    activation_date = db.Column(db.DateTime(timezone=True))
    expiration_date = db.Column(db.DateTime(timezone=True))
    billing_cycle = db.Column(db.String(20))  # monthly, quarterly, semi-annually, annually, biennially, custom
    price = db.Column(db.Integer)  # stored in cents to avoid floating point
    currency = db.Column(db.String(10))  # IRR, USD, EUR, AED, GBP
    payment_status = db.Column(db.String(20))  # paid, unpaid, partially_paid, pending
    renewal_enabled = db.Column(db.Boolean, default=True)
    next_renewal_date = db.Column(db.DateTime(timezone=True))
    invoice_reference = db.Column(db.String(200))
    payment_notes = db.Column(db.Text)

    # Account Access Information
    hosting_panel_url = db.Column(db.String(255))
    panel_username = db.Column(db.String(100))
    ftp_host = db.Column(db.String(255))
    ftp_port = db.Column(db.String(10))
    ssh_enabled = db.Column(db.Boolean, default=False)
    ssh_port = db.Column(db.String(10))
    access_notes = db.Column(db.Text)

    # Status and Administration
    status = db.Column(db.String(20), default='Active', nullable=False, index=True)  # active, inactive, suspended, expired, pending
    hosting_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    domains = db.relationship('Domain', back_populates='hosting', cascade='all, delete-orphan', lazy='select')
    backups = db.relationship('Backup', back_populates='hosting_account', lazy='select')

    def __repr__(self):
        return f'<Hosting {self.hosting_name} - {self.shop.name if self.shop else "unknown"}>'

    # Properties for status checking
    @property
    def is_active(self):
        return self.status == 'Active'

    @property
    def is_inactive(self):
        return self.status == 'Inactive'

    @property
    def is_suspended(self):
        return self.status == 'Suspended'

    @property
    def is_expired(self):
        return self.status == 'Expired'

    @property
    def is_pending(self):
        return self.status == 'Pending'

    @property
    def days_until_expiration(self):
        """Calculate days until hosting expiration."""
        from datetime import date
        if self.expiration_date:
            delta = self.expiration_date.date() - date.today()
            return delta.days
        return None

    @property
    def expiration_status(self):
        """Get expiration status warning level."""
        days = self.days_until_expiration
        if days is None:
            return 'unknown'
        if days <= 7:
            return 'critical'
        if days <= 30:
            return 'warning'
        return 'ok'