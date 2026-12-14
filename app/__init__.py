"""Flask application factory for ShopPilot Management."""
import os
from flask import Flask
from app.extensions import init_extensions
from app.config import config


def create_app(config_name=None):
    """Application factory function."""
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name]) if config_name in config else config['default']

    # Override with environment variables if needed
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or app.config['SECRET_KEY']
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL'
    ) or app.config['SQLALCHEMY_DATABASE_URI']

    init_extensions(app)

    # Register blueprints
    register_blueprints(app)

    # Add error handlers
    register_error_handlers(app)

    # Add shell context
    register_shell_context(app)

    return app


def register_blueprints(app):
    """Register all Flask blueprints."""
    from app.routes.public import public
    from app.routes.authentication import auth
    from app.routes.admin import admin
    from app.routes.shops import shops
    from app.routes.hosting import hosting
    from app.routes.backups import backups
    from app.routes.administrators import administrators
    from app.routes.requests import requests

    app.register_blueprint(public, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(admin, url_prefix='/admin')
    app.register_blueprint(shops, url_prefix='/admin/shops')
    app.register_blueprint(hosting, url_prefix='/admin/hosting')
    app.register_blueprint(backups, url_prefix='/admin/backups')
    app.register_blueprint(activities, url_prefix='/admin/activities')
    app.register_blueprint(administrators, url_prefix='/admin/administrators')
    app.register_blueprint(requests, url_prefix='/admin/requests')


def register_error_handlers(app):
    """Register error handlers."""
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500


def register_shell_context(app):
    """Add shell context for Flask CLI."""
    @app.shell_context_processor
    def make_shell_context():
        from app.models.user import User
        from app.models.shop import Shop
        from app.models.hosting import HostingAccount
        from app.models.backup import Backup
        from app.models.activity_log import ActivityLog
        from app.models.store_request import StoreRequest

        return {
            'db': db,
            'User': User,
            'Shop': Shop,
            'HostingAccount': HostingAccount,
            'Backup': Backup,
            'ActivityLog': ActivityLog,
            'StoreRequest': StoreRequest,
        }