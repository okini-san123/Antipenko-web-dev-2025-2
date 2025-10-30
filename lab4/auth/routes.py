from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from models.models import User
from models.models import db  

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(login=request.form.get('login')).first()
        if user and user.check_password(request.form.get('password', '')):
            login_user(user)
            return redirect(url_for('users.index'))
        flash('Неверные учетные данные', 'danger')
        return render_template('login.html'), 401  
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('users.index'))