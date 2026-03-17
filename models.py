from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    is_shadowbanned = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    confessions = db.relationship('Confession', backref='author', lazy='dynamic')
    reactions = db.relationship('Reaction', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Confession(db.Model):
    __tablename__ = 'confessions'

    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    mood_emoji = db.Column(db.String(10), nullable=False, default='😶')
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    is_visible = db.Column(db.Boolean, default=True, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    reactions = db.relationship('Reaction', backref='confession', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def like_count(self):
        return self.reactions.filter_by(reaction_type='like').count()

    @property
    def dislike_count(self):
        return self.reactions.filter_by(reaction_type='dislike').count()

    @property
    def is_flagged(self):
        from flask import current_app
        text_lower = self.text.lower()
        for keyword in current_app.config.get('FLAGGED_KEYWORDS', []):
            if keyword in text_lower:
                return True
        return False

    @property
    def word_count(self):
        return len(self.text.split())

    def __repr__(self):
        return f'<Confession {self.id}>'


class Reaction(db.Model):
    __tablename__ = 'reactions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('confessions.id'), nullable=False)
    reaction_type = db.Column(db.String(10), nullable=False)  # 'like' or 'dislike'

    __table_args__ = (
        db.UniqueConstraint('user_id', 'post_id', name='unique_user_post_reaction'),
    )

    def __repr__(self):
        return f'<Reaction {self.reaction_type} by User {self.user_id} on Post {self.post_id}>'
