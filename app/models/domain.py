"""Domain model for ShopPilot Management."""
from datetime import datetime, timezone

from app.extensions import db


class Domain(db.Model):
    """Domain associated with a hosting account."""
    __tablename__ = 'domains'

    id = db.Column(db.Integer, primary_key=True)
    hosting_id = db.Column(db.Integer, db.ForeignKey('hosting_accounts.id'), nullable=False, index=True)
    hosting = db.relationship('HostingAccount', back_populates='domains')

    # Domain Name
    domain_name = db.Column(db.String(255), nullable=False, index=True)
    domain_type = db.Column(db.String(20), nullable=False)  # ir, com, net, org, de, io, other
    domain_type_display = db.Column(db.String(50))  # display label

    # Registrar and Owner
    registrar = db.Column(db.String(100))
    domain_owner = db.Column(db.String(255))

    # Dates
    registration_date = db.Column(db.DateTime(timezone=True))
    expiration_date = db.Column(db.DateTime(timezone=True))
    auto_renewal = db.Column(db.Boolean, default=True)

    # Status
    status = db.Column(db.String(20), default='Active', nullable=False)  # active, expired, pending, suspended

    # Nameservers
    nameserver_1 = db.Column(db.String(255))
    nameserver_2 = db.Column(db.String(255))

    # DNS Notes
    dns_notes = db.Column(db.Text)

    # NIC Handle for .ir domains
    nic_handle = db.Column(db.String(100))  # IRNIC Identifier

    # Timestamps
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Domain {self.domain_name} ({self.get_domain_type_display()})>'

    @property
    def get_domain_type_display(self):
        """Return human-readable domain type."""
        types = {
            'ir': '.ir',
            'com': '.com',
            'net': '.net',
            'org': '.org',
            'de': '.de',
            'io': '.io',
            'other': 'Other',
        }
        return types.get(self.domain_type, self.domain_type)

    @property
    def is_ir_domain(self):
        """Check if this is a .ir domain."""
        return self.domain_type == 'ir'

    @property
    def is_active(self):
        return self.status == 'Active'

    @property
    def is_expired(self):
        return self.status == 'Expired'

    @property
    def is_pending(self):
        return self.status == 'Pending'

    @property
    def is_suspended(self):
        return self.status == 'Suspended'