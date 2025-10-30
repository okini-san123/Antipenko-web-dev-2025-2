import sys
from pathlib import Path
from flask_wtf.csrf import CSRFProtect

sys.path.append(str(Path(__file__).parent))

from flask import Flask, request
from config import Config
from models.models import db, VisitLog, Role, User
from flask_login import LoginManager, current_user

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    csrf = CSRFProtect(app)
    db.init_app(app)
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    from models.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from auth.routes import auth_bp
    from users.routes import users_bp
    from visit_log.routes import visit_log_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(visit_log_bp)

    @app.before_request
    def log_visit():
        if request.endpoint and not request.endpoint.startswith('static'):
            log = VisitLog(
                path=request.path,
                user_id=current_user.id if current_user.is_authenticated else None
            )
            db.session.add(log)
            db.session.commit()

    return app

def init_default_data():
    """Инициализация начальных данных"""
    # Создаем роли
    roles = [
        Role(name='Администратор', description='Администратор системы'),
        Role(name='Пользователь', description='Обычный пользователь'),
        Role(name='Модератор', description='Модератор контента')
    ]
    
    for role in roles:
        if not Role.query.filter_by(name=role.name).first():
            db.session.add(role)
    
    db.session.commit()
    
    # Создаем администратора
    admin_role = Role.query.filter_by(name='Администратор').first()
    if admin_role and not User.query.filter_by(login='admin').first():
        admin = User(
            login='admin',
            first_name='Админ',
            last_name='Системный',
            role_id=admin_role.id
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_default_data()
    
    app.run(
        debug=True,
        host='127.0.0.1',
        port=5000,
        use_reloader=False
    )