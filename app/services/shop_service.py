"""Shop service for ShopPilot Management business logic."""
from app.extensions import db
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.activity_log import ActivityLog
import flask


def get_all_stores(filters=None, pagination=True):
    """Get stores with optional filters and pagination."""
    query = Shop.query

    if filters:
        if filters.get('status'):
            query = query.filter(Shop.status == filters['status'])
        if filters.get('search'):
            search_term = f'%{filters["search"]}%'
            query = query.filter(
                db.or_(
                    Shop.name.ilike(search_term),
                    Shop.slug.ilike(search_term),
                    Shop.description.ilike(search_term),
                )
            )

    # Pagination
    page = flask.request.args.get('page', 1, type=int)
    per_page = flask.current_app.config.get('ADMINS_PER_PAGE', 20)
    query = query.order_by(Shop.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return pagination.items, pagination


def create_store(form_data, admin_user):
    """Create a new shop with validation."""
    # Check for duplicate slug
    if Shop.query.filter_by(slug=form_data.get('slug')).first():
        raise ValueError('A store with this slug already exists.')

    shop = Shop(
        name=form_data.get('name'),
        slug=form_data.get('slug'),
        website_url=form_data.get('website_url'),
        admin_panel_url=form_data.get('admin_panel_url'),
        owner_name=form_data.get('owner_name'),
        owner_email=form_data.get('owner_email'),
        status=form_data.get('status', 'Inactive'),
        description=form_data.get('description'),
        internal_notes=form_data.get('internal_notes'),
    )
    db.session.add(shop)
    db.session.commit()

    # Record activity
    try:
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='create_store',
            target_type='shop',
            target_id=shop.id,
            description=f'Store created: {shop.name}',
            ip_address=ip,
        )
        db.session.add(log)
    except Exception:
        pass

    db.session.commit()
    return shop


def update_store(shop_id, form_data, admin_user):
    """Update an existing shop."""
    shop = Shop.query.get_or_404(shop_id)

    # Update fields
    shop.name = form_data.get('name', shop.name)
    new_slug = form_data.get('slug')
    if new_slug and new_slug != shop.slug:
        if Shop.query.filter_by(slug=new_slug).first():
            raise ValueError('A store with this slug already exists.')
        shop.slug = new_slug
    shop.website_url = form_data.get('website_url', shop.website_url)
    shop.admin_panel_url = form_data.get('admin_panel_url', shop.admin_panel_url)
    shop.owner_name = form_data.get('owner_name', shop.owner_name)
    shop.owner_email = form_data.get('owner_email', shop.owner_email)
    shop.status = form_data.get('status', shop.status)
    shop.description = form_data.get('description', shop.description)
    shop.internal_notes = form_data.get('internal_notes', shop.internal_notes)

    db.session.add(shop)

    # Record activity
    try:
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='edit_store',
            target_type='shop',
            target_id=shop.id,
            description=f'Store edited: {shop.name}',
            ip_address=ip,
        )
        db.session.add(log)
    except Exception:
        pass

    db.session.commit()
    return shop


def toggle_store_status(shop_id, admin_user):
    """Toggle shop status between Active and Inactive."""
    shop = Shop.query.get_or_404(shop_id)
    if shop.status == 'Active':
        shop.deactivate()
    else:
        shop.activate()

    # Record activity
    try:
        ip = flask.request.remote_addr if flask.has_request_context() else None
        log = ActivityLog(
            actor_id=admin_user.id,
            action='activate_store' if shop.status == 'Active' else 'deactivate_store',
            target_type='shop',
            target_id=shop.id,
            description=f'Store {"activated" if shop.status == "Active" else "deactivated"}: {shop.name}',
            ip_address=ip,
        )
        db.session.add(log)
    except Exception:
        pass

    db.session.commit()
    return shop


def get_store_with_hosting(shop_id):
    """Get shop with its hosting account."""
    shop = Shop.query.options(db.joinedload(Shop.hosting_account)).get_or_404(shop_id)
    return shop


def check_hosting_exists(shop_id):
    """Check if a hosting account exists for this shop."""
    return HostingAccount.query.filter_by(shop_id=shop_id).first() is not None