from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from models import db, Confession, Reaction
from forms import ConfessionForm
from email_service import send_submission_email

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    confessions = Confession.query.filter_by(is_visible=True) \
        .join(Confession.author) \
        .filter_by(is_shadowbanned=False) \
        .order_by(Confession.timestamp.desc()) \
        .all()

    # Build a dict of user reactions for the current user
    user_reactions = {}
    if current_user.is_authenticated:
        reactions = Reaction.query.filter_by(user_id=current_user.id).all()
        for r in reactions:
            user_reactions[r.post_id] = r.reaction_type

    return render_template('index.html', confessions=confessions, user_reactions=user_reactions)


@main_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit():
    form = ConfessionForm()
    if form.validate_on_submit():
        confession = Confession(
            text=form.text.data.strip(),
            mood_emoji=form.mood_emoji.data,
            author_id=current_user.id,
            is_visible=not current_user.is_shadowbanned
        )
        db.session.add(confession)
        db.session.commit()

        # Send async email
        try:
            from flask import current_app
            mail = current_app.extensions.get('mail')
            if mail and current_app.config.get('MAIL_USERNAME'):
                send_submission_email(current_user, confession, mail)
        except Exception as e:
            current_app.logger.error(f'Email send error: {e}')

        flash('Your confession has been cast into the void.', 'success')
        return redirect(url_for('main.index'))

    return render_template('submit.html', form=form)


@main_bp.route('/post/<int:id>')
def view_post(id):
    confession = Confession.query.get_or_404(id)

    if not confession.is_visible and (not current_user.is_authenticated or not current_user.is_admin):
        from flask import abort
        abort(404)

    user_reaction = None
    if current_user.is_authenticated:
        reaction = Reaction.query.filter_by(user_id=current_user.id, post_id=id).first()
        if reaction:
            user_reaction = reaction.reaction_type

    return render_template('post.html', confession=confession, user_reaction=user_reaction)
