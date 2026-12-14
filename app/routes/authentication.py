"""Authentication routes for ShopPilot Management."""
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.extensions import app
from app.models.user import User
from app.services.authentication_service import authenticate_user
from app.forms import LoginForm

auth = Blueprint('auth', __name__, url_prefix='/auth')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if current_user.is_authenticated:
        flash('You are already logged in.', 'info')
        return redirect(url_for('admin.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = authenticate_user(form.username.data, form.password.data)
        if user:
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')

            # Redirect based on role
            next_page = request.args.get('next')
            if not next_page or not next_page.startswith('/'):
                next_page = url_for('admin.dashboard')
            return redirect(next_page)
        else:
            flash('Invalid username or password.', 'error')

    return render_template('auth/login.html', title='Login', form=form)


@auth.route('/logout')
@login_required
def logout():
    """Logout endpoint."""
    from app.services.authentication_service import revoke_user_session
    revoke_user_session(current_user.id)
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('public.home'))