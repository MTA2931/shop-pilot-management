import pytest


@pytest.fixture
def app():
    from app import create_app
    from app.extensions import db
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.app_context():
        db.create_all()
        # Create test users with proper role values
        admin_user = User(
            username='adminuser',
            email='admin@shoppilot-management.local',
            role='ADMIN',
            is_active=True
        )
        admin_user.set_password('password123')

        developer_user = User(
            username='devuser',
            email='dev@shoppilot-management.local',
            role='DEVELOPER',
            is_active=True
        )
        developer_user.set_password('password123')

        super_admin_user = User(
            username='superuser',
            email='super@shoppilot-management.local',
            role='SUPER ADMIN',
            is_active=True
        )
        super_admin_user.set_password('password123')

        db.session.add(admin_user)
        db.session.add(developer_user)
        db.session.add(super_admin_user)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_user(app):
    with app.app_context():
        return User.query.filter_by(role='ADMIN').first()


@pytest.fixture
def developer_user(app):
    with app.app_context():
        return User.query.filter_by(role='DEVELOPER').first()


@pytest.fixture
def shop_fixture(app, db):
    """Create a test shop."""
    from app.models.shop import Shop
    shop = Shop(
        name='Test Shop',
        slug='test-shop',
        website_url='https://test-shop.shoppilot-management.local',
        status='Active'
    )
    db.session.add(shop)
    db.session.commit()
    return shop


@pytest.fixture
def hosting_data_fixture(shop_fixture):
    """Create test hosting data."""
    return {
        'hosting_name': 'Test Hosting',
        'hosting_provider': 'Test Provider',
        'hosting_type': 'shared',
        'server_operating_system': 'linux',
        'control_panel': 'cpanel',
        'package_name': 'Basic Plan',
        'disk_space_gb': 50,
        'bandwidth_gb': 1000,
        'ram_gb': 2,
        'cpu_cores': 2,
        'websites_allowed': 5,
        'databases_allowed': 3,
        'email_accounts_allowed': 10,
        'ssl_included': True,
        'backup_included': True,
        'daily_traffic_limit_gb': 10,
        'additional_features_notes': 'Some additional features',
        'primary_domain': 'example.com',
        'domains': [
            {
                'domain_name': 'example.com',
                'domain_type': 'com',
                'registrar': 'Example Registrar',
                'domain_owner': 'Test User',
                'registration_date': '2024-01-15',
                'expiration_date': '2025-01-15',
                'auto_renewal': True,
                'status': 'active',
                'nameserver_1': 'ns1.example.com',
                'nameserver_2': 'ns2.example.com',
                'dns_notes': 'Primary DNS',
            }
        ],
        'purchase_date': '2024-01-20',
        'activation_date': '2024-01-25',
        'expiration_date': '2025-01-25',
        'billing_cycle': 'annually',
        'price': 120000,  # 1200.00 IRR in cents
        'currency': 'IRR',
        'payment_status': 'pending',
        'renewal_enabled': True,
        'next_renewal_date': '2025-01-25',
        'invoice_reference': 'INV-2024-001',
        'payment_notes': 'Test payment notes',
        'hosting_panel_url': 'https://panel.example.com',
        'panel_username': 'admin',
        'ftp_host': 'ftp.example.com',
        'ftp_port': '21',
        'ssh_enabled': True,
        'ssh_port': '22',
        'access_notes': 'Access notes',
    }