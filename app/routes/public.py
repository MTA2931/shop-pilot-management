"""Public website routes for ShopPilot Management."""
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user

public = Blueprint('public', __name__)


@public.route('/')
def home():
    """Home page."""
    return render_template('public/home.html', title='ShopPilot Management')


@public.route('/about')
def about():
    """About ShopPilot page."""
    return render_template('public/about.html', title='About ShopPilot')


@public.route('/features')
def features():
    """Features page."""
    return render_template('public/features.html', title='Features')


@public.route('/how-it-works')
def how_it_works():
    """How It Works page."""
    return render_template('public/how_it_works.html', title='How It Works')


@public.route('/contact')
def contact():
    """Contact page."""
    return render_template('public/contact.html', title='Contact')


@public.route('/request-store', methods=['GET', 'POST'])
def request_store():
    """Store request page."""
    if request.method == 'POST':
        # Process store request
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone_number = request.form.get('phone_number')
        desired_store_name = request.form.get('desired_store_name')
        business_category = request.form.get('business_category')
        description = request.form.get('description')
        additional_notes = request.form.get('additional_notes')

        # Validate inputs
        if not full_name or not email or not desired_store_name:
            flash('All required fields must be filled out.', 'error')
            return redirect(url_for('public.request_store'))

        # Check for duplicate request
        from app.models.store_request import StoreRequest
        existing = StoreRequest.query.filter_by(email=email).first()
        if existing:
            flash('A store request already exists for this email address.', 'error')
            return redirect(url_for('public.request_store'))

        from app.models.store_request import StoreRequest
        from app import db
        from app.services.authentication_service import authenticate_user
        from flask import current_app

        # Create store request with 'Pending' status
        store_request = StoreRequest(
            full_name=full_name,
            email=email,
            phone_number=phone_number,
            desired_store_name=desired_store_name,
            business_category=business_category,
            description=description,
            additional_notes=additional_notes,
            status='Pending',
        )
        db.session.add(store_request)
        db.session.commit()

        # Record activity
        try:
            import flask
            ip = flask.request.remote_addr if flask.has_request_context() else None
            from app.models.activity_log import ActivityLog
            log = ActivityLog(
                actor_id=None,
                action='create_store_request',
                target_type='store_request',
                target_id=store_request.id,
                description=f'New store request from {email}',
                ip_address=ip,
            )
            db.session.add(log)
        except Exception:
            pass

        db.session.commit()
        flash('Store request submitted successfully! It is pending administrator review.', 'success')
        return redirect(url_for('public.request_store'))

    return render_template('public/request_store.html', title='Request a Store')