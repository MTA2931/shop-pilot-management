"""System settings service for ShopPilot Management."""
from flask import current_app
from app.extensions import db
from app.models.system_setting import SystemSetting


def get_setting(key, default=None):
    """Retrieve a setting value."""
    try:
        setting = SystemSetting.query.filter_by(key=key).first()
        if setting:
            return setting.value
        return default
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve setting {key}: {str(e)}")
        raise


def set_setting(key, value, description="", is_sensitive=False):
    """Create or update a setting."""
    try:
        # Prevent storing sensitive values as ordinary settings
        sensitive_keys = ["password", "secret", "token", "api_key", "credit_card"]
        if is_sensitive or any(sensitive_key in key.lower() for sensitive_key in sensitive_keys):
            raise ValueError(f"Cannot store sensitive value for key: {key}")
        
        setting = SystemSetting.query.filter_by(key=key).first()
        if setting:
            setting.value = str(value)
            setting.description = description
        else:
            from models.system_setting import SystemSetting as SS
            setting = SS(key=key, value=str(value), description=description)
            db.session.add(setting)
        db.session.commit()
        return setting
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to set setting {key}: {str(e)}")
        raise


def get_all_settings():
    """Retrieve all settings."""
    try:
        settings = SystemSetting.query.all()
        result = {}
        for setting in settings:
            # Never expose sensitive values
            if setting.key not in ["password", "secret", "token", "api_key"]:
                result[setting.key] = setting.value
        return result
    except Exception as e:
        current_app.logger.error(f"Failed to retrieve all settings: {str(e)}")
        raise