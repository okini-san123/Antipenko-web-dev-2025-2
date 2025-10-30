import pytest
from app import create_app
from models.models import db, User, Role
from sqlalchemy.exc import IntegrityError

@pytest.fixture(scope='function')
def test_client():
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False
    })
    
    with app.app_context():
        db.create_all()
        
        # очистка данных перед тестом
        db.session.query(User).delete()
        db.session.query(Role).delete()
        
        # создание тестовых ролей
        admin_role = Role(name='Администратор')
        user_role = Role(name='Пользователь')
        db.session.add_all([admin_role, user_role])
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
        
        # создание тестового пользователя
        admin = User(
            login='admin',
            first_name='Admin',
            role_id=admin_role.id
        )
        admin.set_password('adminpass')
        db.session.add(admin)
        db.session.commit()

    with app.test_client() as client:
        yield client

    # очистка после всех тестов
    with app.app_context():
        db.drop_all()