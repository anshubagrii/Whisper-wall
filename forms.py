from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from models import User


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message='Username is required.'),
        Length(min=3, max=80, message='Username must be 3–80 characters.')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=6, message='Password must be at least 6 characters.')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password.'),
        EqualTo('password', message='Passwords do not match.')
    ])
    submit = SubmitField('Create Account')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('This username is already taken.')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('An account with this email already exists.')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[
        DataRequired(message='Email is required.'),
        Email(message='Please enter a valid email address.')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required.')
    ])
    submit = SubmitField('Sign In')


class ForgotPasswordForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message='Username is required.')
    ])
    submit = SubmitField('Find Account')


class ResetPasswordForm(FlaskForm):
    new_password = PasswordField('New Password', validators=[
        DataRequired(message='Password is required.'),
        Length(min=6, message='Password must be at least 6 characters.')
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message='Please confirm your password.'),
        EqualTo('new_password', message='Passwords do not match.')
    ])
    submit = SubmitField('Reset Password')


MOOD_CHOICES = [
    ('😊', '😊 Happy'),
    ('😢', '😢 Sad'),
    ('😡', '😡 Angry'),
    ('😰', '😰 Anxious'),
    ('🤫', '🤫 Secret'),
    ('💔', '💔 Heartbroken'),
    ('🔥', '🔥 Passionate'),
    ('😶', '😶 Neutral'),
    ('🥺', '🥺 Vulnerable'),
    ('✨', '✨ Hopeful'),
    ('😈', '😈 Mischievous'),
    ('💀', '💀 Dark Humor'),
]


class ConfessionForm(FlaskForm):
    text = TextAreaField('Your Confession', validators=[
        DataRequired(message='Confession text is required.'),
        Length(min=10, max=1000, message='Confession must be 10–1000 characters.')
    ])
    mood_emoji = SelectField('Mood', choices=MOOD_CHOICES, validators=[
        DataRequired(message='Please select a mood.')
    ])
    submit = SubmitField('Cast Into the Void')
