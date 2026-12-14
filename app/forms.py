"""Forms for ShopPilot Management."""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Optional, Length


class LoginForm(FlaskForm):
    """Login form for administrators."""
    username = StringField(
        'Username',
        validators=[DataRequired(message='Username is required.')]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(message='Password is required.')]
    )
    remember = StringField('Remember Me', validators=[Optional()])
    submit = SubmitField('Login')