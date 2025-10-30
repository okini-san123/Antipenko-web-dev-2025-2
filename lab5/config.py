import os

# class Config:
#     SECRET_KEY = os.environ.get('SECRET_KEY') or 'secretkey'
#     SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:5428@localhost/myflaskdb'#'mysql+pymysql://OlegGavrilovv:NewPasswordForDB1234@OlegGavrilovv.mysql.pythonanywhere-services.com/OlegGavrilovv$myflaskdb'#
#     SQLALCHEMY_TRACK_MODIFICATIONS = False

    #

class Config:
    SECRET_KEY = 'secretkey'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # Для тестов
    SQLALCHEMY_TRACK_MODIFICATIONS = False