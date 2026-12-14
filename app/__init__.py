
"""Flask application factory for ShopPilot Management."""

import os

from flask import Flask, render_template

from app.config import config
from app.extensions import db, init_extensions


def register_models():
    """
    Import all database models before database initialization.

    SQLAlchemy must know about every model before create_all().
    """

    from app.models.user import User
    from app.models.shop import Shop
    from app.models.hosting import HostingAccount
    from app.models.backup import Backup
    from app.models.activity_log import ActivityLog
    from app.models.store_request import StoreRequest
    from app.models.system_setting import SystemSetting

    # Keep references available and prevent unused-import warnings.
    return (
        User,
        Shop,
        HostingAccount,
        Backup,
        ActivityLog,
        StoreRequest,
        SystemSetting,
    )


def create_app(config_name=None):
    """Create and configure the Flask application."""

    if config_name is None:
        config_name = os.environ.get("FLASK_CONFIG", "default")

    app = Flask(__name__)

    # Load application configuration.
    config_class = config.get(config_name, config["default"])
    app.config.from_object(config_class)

    # Environment overrides.
    app.config["SECRET_KEY"] = (
        os.environ.get("SECRET_KEY")
        or app.config.get("SECRET_KEY")
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        os.environ.get("DATABASE_URL")
        or app.config["SQLALCHEMY_DATABASE_URI"]
    )

    # Initialize Flask extensions.
    init_extensions(app)

    # Register all known SQLAlchemy models.
    register_models()

    # Create missing database tables.
    # This does NOT delete existing tables or records.
    with app.app_context():
        db.create_all()

    # Register blueprints.
    from app.routes.public import public
    from app.routes.authentication import auth
    from app.routes.admin import admin

    app.register_blueprint(public, url_prefix="/")
    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(admin, url_prefix="/admin")

    # Register error handlers.
    register_error_handlers(app)

    # Register Flask shell context.
    register_shell_context(app)

    return app


def register_error_handlers(app):
    """Register application error handlers."""

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500


def register_shell_context(app):
    """Register useful objects for Flask CLI and shell."""

    @app.shell_context_processor
    def make_shell_context():
        from app.models.user import User
        from app.models.shop import Shop
        from app.models.hosting import HostingAccount
        from app.models.backup import Backup
        from app.models.activity_log import ActivityLog
        from app.models.store_request import StoreRequest
        from app.models.system_setting import SystemSetting

        return {
            "db": db,
            "User": User,
            "Shop": Shop,
            "HostingAccount": HostingAccount,
            "Backup": Backup,
            "ActivityLog": ActivityLog,
            "StoreRequest": StoreRequest,
            "SystemSetting": SystemSetting,
        }
