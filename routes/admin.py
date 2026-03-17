from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from functools import wraps
from sqlalchemy import func
from models import db, User, Confession, Reaction

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Access denied. Administrators only.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@admin_required
def dashboard():
    total_users = User.query.count()
    total_posts = Confession.query.count()
    visible_posts = Confession.query.filter_by(is_visible=True).count()
    hidden_posts = total_posts - visible_posts

    # Most used mood emoji
    top_emoji_result = db.session.query(
        Confession.mood_emoji, func.count(Confession.mood_emoji).label('cnt')
    ).group_by(Confession.mood_emoji).order_by(func.count(Confession.mood_emoji).desc()).first()
    top_emoji = top_emoji_result[0] if top_emoji_result else '😶'
    top_emoji_count = top_emoji_result[1] if top_emoji_result else 0

    total_reactions = Reaction.query.count()
    total_likes = Reaction.query.filter_by(reaction_type='like').count()
    total_dislikes = Reaction.query.filter_by(reaction_type='dislike').count()

    # Flagged posts
    flagged_keywords = current_app.config.get('FLAGGED_KEYWORDS', [])
    all_confessions = Confession.query.order_by(Confession.timestamp.desc()).all()
    flagged_posts = [c for c in all_confessions if c.is_flagged]

    # Recent confessions for moderation
    recent_confessions = Confession.query.order_by(Confession.timestamp.desc()).limit(50).all()

    # Shadowbanned users count
    shadowbanned_count = User.query.filter_by(is_shadowbanned=True).count()

    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_posts=total_posts,
                           visible_posts=visible_posts,
                           hidden_posts=hidden_posts,
                           top_emoji=top_emoji,
                           top_emoji_count=top_emoji_count,
                           total_reactions=total_reactions,
                           total_likes=total_likes,
                           total_dislikes=total_dislikes,
                           flagged_posts=flagged_posts,
                           recent_confessions=recent_confessions,
                           shadowbanned_count=shadowbanned_count)


@admin_bp.route('/hide/<int:id>', methods=['POST'])
@admin_required
def hide_post(id):
    confession = Confession.query.get_or_404(id)
    confession.is_visible = not confession.is_visible
    db.session.commit()
    action = 'restored' if confession.is_visible else 'hidden'
    flash(f'Confession #{id} has been {action}.', 'info')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/shadowban/<int:user_id>', methods=['POST'])
@admin_required
def shadowban(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('Cannot shadowban an admin.', 'danger')
        return redirect(url_for('admin.users'))

    user.is_shadowbanned = not user.is_shadowbanned
    db.session.commit()
    action = 'muzzled' if user.is_shadowbanned else 'unmuzzled'
    flash(f'User "{user.username}" has been {action}.', 'info')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users')
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)
