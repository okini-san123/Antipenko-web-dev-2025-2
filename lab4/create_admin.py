from app import create_app
from models.models import db, User, Role

app = create_app()

with app.app_context():
    # Проверяем существование роли
    admin_role = Role.query.filter_by(name='Администратор').first()
    
    # Если роль не найдена - создаем
    if not admin_role:
        admin_role = Role(
            name='Администратор', 
            description='Администратор системы'
        )
        db.session.add(admin_role)
        try:
            db.session.commit()
            print("Роль 'Администратор' создана")
        except Exception as e:
            db.session.rollback()
            print(f"Ошибка при создании роли: {str(e)}")
            exit()

    # Проверяем существование пользователя
    admin = User.query.filter_by(login='admin').first()
    
    if not admin:
        admin = User(
            login='admin',
            first_name='Admin',
            last_name='System',
            role_id=admin_role.id
        )
        admin.set_password('SecurePassword123!')
        db.session.add(admin)
        try:
            db.session.commit()
            print("Администратор создан!")
        except Exception as e:
            db.session.rollback()
            print(f"Ошибка при создании пользователя: {str(e)}")
    else:
        print("Пользователь 'admin' уже существует")