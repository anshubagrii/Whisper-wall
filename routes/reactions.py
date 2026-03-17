from flask import Blueprint, jsonify, request, current_app
from flask_login import login_required, current_user
from models import db, Confession, Reaction, User
from email_service import send_milestone_email

reactions_bp = Blueprint('reactions', __name__)


@reactions_bp.route('/react/<int:post_id>', methods=['POST'])
@login_required
def react(post_id):
    confession = Confession.query.get_or_404(post_id)
    data = request.get_json()

    if not data or 'reaction_type' not in data:
        return jsonify({'error': 'Missing reaction_type'}), 400

    reaction_type = data['reaction_type']
    if reaction_type not in ('like', 'dislike'):
        return jsonify({'error': 'Invalid reaction_type'}), 400

    existing = Reaction.query.filter_by(user_id=current_user.id, post_id=post_id).first()

    if existing:
        if existing.reaction_type == reaction_type:
            # Toggle off: remove the reaction
            db.session.delete(existing)
            db.session.commit()
        else:
            # Switch reaction type
            existing.reaction_type = reaction_type
            db.session.commit()
    else:
        # New reaction
        reaction = Reaction(
            user_id=current_user.id,
            post_id=post_id,
            reaction_type=reaction_type
        )
        db.session.add(reaction)
        db.session.commit()

    # Check milestone
    like_count = confession.like_count
    if like_count == 50:
        try:
            author = User.query.get(confession.author_id)
            mail = current_app.extensions.get('mail')
            if mail and author and current_app.config.get('MAIL_USERNAME'):
                send_milestone_email(author, confession, mail)
        except Exception as e:
            current_app.logger.error(f'Milestone email error: {e}')

    # Get current user's reaction state
    current_reaction = Reaction.query.filter_by(user_id=current_user.id, post_id=post_id).first()

    return jsonify({
        'likes': confession.like_count,
        'dislikes': confession.dislike_count,
        'user_reaction': current_reaction.reaction_type if current_reaction else None
    })
