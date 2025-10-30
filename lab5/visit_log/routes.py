from flask import Blueprint, render_template, request, send_file
from flask_login import login_required, current_user
from models.models import db, VisitLog, User
from sqlalchemy import func
from io import BytesIO, StringIO
import csv

visit_log_bp = Blueprint('visit_log', __name__)

def get_user_fio(user):
    if user:
        return f"{user.last_name} {user.first_name} {user.middle_name or ''}".strip()
    return "Неаутентифицированный пользователь"

@visit_log_bp.route('/visit-log')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    query = VisitLog.query.order_by(VisitLog.created_at.desc())
    if current_user.role.name == 'Пользователь':
        query = query.filter(VisitLog.user_id == current_user.id)
    logs = query.paginate(page=page, per_page=per_page)
    return render_template('visit_log.html', logs=logs, get_user_fio=get_user_fio)

@visit_log_bp.route('/visit-log/by-page')
@login_required
def by_page():
    if current_user.role.name == 'Пользователь':
        stats = db.session.query(
            VisitLog.path,
            func.count(VisitLog.id)
        ).filter(VisitLog.user_id == current_user.id).group_by(VisitLog.path).order_by(func.count(VisitLog.id).desc()).all()
    else:
        stats = db.session.query(
            VisitLog.path,
            func.count(VisitLog.id)
        ).group_by(VisitLog.path).order_by(func.count(VisitLog.id).desc()).all()
    return render_template('visit_log_by_page.html', stats=stats)

@visit_log_bp.route('/visit-log/by-page/export')
@login_required
def export_by_page():
    try:
        if current_user.role.name == 'Пользователь':
            stats = db.session.query(
                VisitLog.path,
                func.count(VisitLog.id)
            ).filter(VisitLog.user_id == current_user.id).group_by(VisitLog.path).order_by(func.count(VisitLog.id).desc()).all()
        else:
            stats = db.session.query(
                VisitLog.path,
                func.count(VisitLog.id)
            ).group_by(VisitLog.path).order_by(func.count(VisitLog.id).desc()).all()

        si = StringIO()
        cw = csv.writer(si, delimiter=',')
        cw.writerow(['Страница', 'Количество посещений'])

        for path, count in stats:
            cw.writerow([path, count])

        output = BytesIO()
        output.write(b'\xEF\xBB\xBF')  # UTF-8 BOM
        output.write(si.getvalue().encode('utf-8'))
        output.seek(0)

        return send_file(
            output,
            mimetype='text/csv; charset=utf-8',
            as_attachment=True,
            download_name='visits_by_page.csv'
        )
    except Exception as e:
        current_app.logger.error(f"Export error: {str(e)}")
        flash('Ошибка при экспорте данных', 'danger')
        return redirect(url_for('visit_log.by_page'))

@visit_log_bp.route('/visit-log/by-user')
@login_required
def by_user():
    if current_user.role.name == 'Пользователь':
        stats = db.session.query(
            VisitLog.user_id,
            func.count(VisitLog.id)
        ).filter(VisitLog.user_id == current_user.id).group_by(VisitLog.user_id).order_by(func.count(VisitLog.id).desc()).all()
    else:
        stats = db.session.query(
            VisitLog.user_id,
            func.count(VisitLog.id)
        ).group_by(VisitLog.user_id).order_by(func.count(VisitLog.id).desc()).all()
    users = {u.id: u for u in User.query.all()}
    return render_template('visit_log_by_user.html', stats=stats, users=users, get_user_fio=get_user_fio)

