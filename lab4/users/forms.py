from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField
from wtforms.validators import DataRequired, Length, Regexp, ValidationError
from models.models import User
import re

def password_validator(form, field):
    password = field.data
    errors = []
    
    # Разрешённые символы 
    allowed = r'^[A-Za-zА-Яа-я0-9~!?@#$%&\^*_\-+()\[\]{}><\/\\|"\'.,:;]+$'
    if not re.match(allowed, password):
        errors.append("Содержит запрещенные символы")
    if len(password) < 8 or len(password) > 128:
        errors.append("Длина должна быть 8-128 символов")
    if re.search(r'\s', password):
        errors.append("Не должно содержать пробелов")
    if not re.search(r'[A-ZА-Я]', password):
        errors.append("Нужна минимум 1 заглавная буква")
    if not re.search(r'[a-zа-я]', password):
        errors.append("Нужна минимум 1 строчная буква")
    if not re.search(r'\d', password):
        errors.append("Требуется минимум 1 цифра")
    
    if errors:
        raise ValidationError(' | '.join(errors))

class UserForm(FlaskForm):
    login = StringField('Логин', validators=[
            DataRequired(message="Обязательное поле"),
            Length(min=5, max=20, message="Длина 5-20 символов"),
            Regexp(r'^[A-Za-z0-9]+$', message="Только латинские буквы и цифры"),
            lambda form, field: User.query.filter_by(login=field.data).first() 
                and ValidationError('Логин уже занят')
        ])
    
    password = PasswordField('Пароль', validators=[
        DataRequired(message="Обязательное поле"),
        password_validator
    ])
    
    first_name = StringField('Имя', validators=[
        DataRequired(message="Обязательное поле"),
        Length(max=50)
    ])
    
    last_name = StringField('Фамилия', validators=[
        DataRequired(message="Обязательное поле"),
        Length(max=50)
    ])
    
    middle_name = StringField('Отчество', validators=[
        Length(max=50)
    ])
    
    role_id = SelectField('Роль', coerce=int, validators=[
        DataRequired(message="Выберите роль")
    ])

class ChangePasswordForm(FlaskForm):
    class Meta:
        csrf = False  
    
    old_password = PasswordField('Старый пароль', validators=[
        DataRequired(message="Введите текущий пароль")
    ])
    
    new_password = PasswordField('Новый пароль', validators=[
        DataRequired(message="Введите новый пароль"),
        password_validator
    ])
    
    confirm_password = PasswordField('Повторите пароль', validators=[
        DataRequired(message="Подтвердите новый пароль")
    ])

    def validate(self, extra_validators=None):
        # вызов базовой влидации
        if not super().validate(extra_validators=extra_validators):
            return False
            
        #совпадение паролей
        if self.new_password.data != self.confirm_password.data:
            self.confirm_password.errors.append("Пароли не совпадают")
            return False
            
        return True