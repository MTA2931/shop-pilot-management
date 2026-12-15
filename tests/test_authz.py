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