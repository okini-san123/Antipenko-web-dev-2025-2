from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.models import db, User, Role
from .forms import UserForm, ChangePasswordForm
from sqlalchemy.exc import IntegrityError
from functools import wraps

users_bp = Blueprint('users', __name__)

def check_rights(roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role.name not in roles:
                flash("У вас недостаточно прав для доступа к данной странице.", "danger")
                return redirect(url_for('users.index'))
            return view_func(*args, **kwargs)
        return wrapped_view
    return decorator

@users_bp.route('/')
@login_required
def index():
    users = User.query.all()
    return render_template('index.html', users=users)

@users_bp.route('/create', methods=['GET', 'POST'])
@login_required
@check_rights(['Администратор'])
def create_user():
    form = UserForm()
    form.role_id.choices = [(r.id, r.name) for r in Role.query.all()]

    if form.validate_on_submit():
        try:
            new_user = User(
                login=form.login.data,
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                middle_name=form.middle_name.data,
                role_id=form.role_id.data
            )
            new_user.set_password(form.password.data)
            db.session.add(new_user)
            db.session.commit()
            flash('Пользователь успешно создан!', 'success')
            return redirect(url_for('users.index'))
        except IntegrityError as e:
            db.session.rollback()
            if 'users.login' in str(e):
                flash('Пользователь с таким логином уже существует', 'danger')
            else:
                flash(f'Ошибка базы данных: {str(e)}', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка: {str(e)}', 'danger')

    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'danger')

    return render_template('user_form.html', form=form, user=None)

@users_bp.route('/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if current_user.role.name != 'Администратор' and current_user.id != user.id:
        flash("У вас недостаточно прав для доступа к данной странице.", "danger")
        return redirect(url_for('users.index'))

    form = UserForm(obj=user)
    del form.login
    del form.password
    form.role_id.choices = [(r.id, r.name) for r in Role.query.all()]

    if current_user.role.name == 'Пользователь':
        form.role_id.render_kw = {'disabled': True}

    if form.validate_on_submit():
        try:
            user.first_name = form.first_name.data
            user.last_name = form.last_name.data
            user.middle_name = form.middle_name.data
            if current_user.role.name == 'Администратор':
                user.role_id = form.role_id.data
            db.session.commit()
            flash('Данные обновлены!', 'success')
            return redirect(url_for('users.view_user', user_id=user.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('user_form.html', form=form, user=user)

@users_bp.route('/<int:user_id>/delete', methods=['POST'])
@login_required
@check_rights(['Администратор'])
def delete_user(user_id):
    if current_user.id == user_id:
        flash("Нельзя удалить самого себя", 'danger')
        return redirect(url_for('users.index'))

    user = User.query.get_or_404(user_id)
    try:
        db.session.delete(user)
        db.session.commit()
        flash("Пользователь удален", 'success')
    except Exception as e:
        db.session.rollback()
        flash(f"Ошибка при удалении: {str(e)}", 'danger')

    return redirect(url_for('users.index'))

@users_bp.route('/<int:user_id>')
@login_required
def view_user(user_id):
    user = User.query.get_or_404(user_id)
    if current_user.role.name == 'Пользователь' and current_user.id != user.id:
        flash("У вас недостаточно прав для доступа к данной странице.", "danger")
        return redirect(url_for('users.index'))
    return render_template('view_user.html', user=user)

@users_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()

    if form.validate_on_submit():
        if not current_user.check_password(form.old_password.data):
            flash("Неверный текущий пароль", 'danger')
            return redirect(url_for('users.change_password'))

        try:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Пароль успешно изменен!", 'success')
            return redirect(url_for('users.index'))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка: {str(e)}", 'danger')

    return render_template('change_password.html', form=form)
