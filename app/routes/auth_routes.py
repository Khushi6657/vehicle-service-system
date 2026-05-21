from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_user_by_email, add_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    if 'user_email' in session:
        return redirect(url_for('user.user_dashboard'))  # Already logged in
    return redirect(url_for('auth.login'))  # Not logged in

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = get_user_by_email(email)
        if user and user.password == password:
            session['user_email'] = user.email  # store email only
            return redirect(url_for('user.user_dashboard'))
        else:
            return render_template('login.html', error="Invalid email or password!")
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        existing_user = get_user_by_email(email)
        if existing_user:
            return "Email already exists!"
        else:
            add_user(name, email, password)
            return redirect(url_for('auth.login'))
    return render_template('register.html')


@auth_bp.route('/logout')
def logout():
    session.pop('user_email', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

