from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Length

class LoginForm(FlaskForm):
    login = StringField('Логин', validators=[
        DataRequired(message="Логин обязателен для заполнения"),
        Length(min=5, max=20, message="Логин должен быть от 5 до 20 символов")
    ])
    
    password = PasswordField('Пароль', validators=[
        DataRequired(message="Пароль обязателен для заполнения")
    ])