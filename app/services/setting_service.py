
"""System settings service for ShopPilot Management."""

from flask import current_app

from app.extensions import db
from app.models.system_setting import SystemSetting


SENSITIVE_KEYWORDS = (
    "password",
    "secret",
    "token",
    "api_key",
    "apikey",
    "access_key",
    "private_key",
    "credit_card",
    "card_number",
    "cvv",
)


def _validate_setting_key(key):
    """Validate a setting key."""

    if not isinstance(key, str) or not key.strip():
        raise ValueError("Setting key must be a non-empty string.")

    return key.strip()


def _is_sensitive_key(key):
    """Check whether a setting key contains sensitive information."""

    normalized_key = key.lower().replace("-", "_").replace(" ", "_")

    return any(
        keyword in normalized_key
        for keyword in SENSITIVE_KEYWORDS
    )


def get_setting(key, default=None):
    """Retrieve a setting value by key."""

    key = _validate_setting_key(key)

    try:
        setting = SystemSetting.query.filter_by(
            key=key
        ).first()

        return setting.value if setting else default

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve setting: %s", key
        )
        raise


def set_setting(key, value, description="", is_sensitive=False):
    """Create or update a non-sensitive setting."""

    key = _validate_setting_key(key)

    if is_sensitive or _is_sensitive_key(key):
        raise ValueError(
            f"Cannot store sensitive value for key: {key}"
        )

    if value is None:
        raise ValueError("Setting value cannot be None.")

    try:
        setting = SystemSetting.query.filter_by(
            key=key
        ).first()

        if setting:
            setting.value = str(value)
            setting.description = description or ""
        else:
            setting = SystemSetting(
                key=key,
                value=str(value),
                description=description or "",
            )

            db.session.add(setting)

        db.session.commit()

        return setting

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Failed to save setting: %s", key
        )
        raise


def get_all_settings():
    """Retrieve all non-sensitive settings as a dictionary."""

    try:
        settings = SystemSetting.query.all()

        return {
            setting.key: setting.value
            for setting in settings
            if not _is_sensitive_key(setting.key)
        }

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve all settings"
        )
        raise


def delete_setting(key):
    """Delete a setting by key."""

    key = _validate_setting_key(key)

    try:
        setting = SystemSetting.query.filter_by(
            key=key
        ).first()

        if not setting:
            return False

        db.session.delete(setting)
        db.session.commit()

        return True

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Failed to delete setting: %s", key
        )
        raise
