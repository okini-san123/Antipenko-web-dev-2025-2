import os
from datetime import timezone
import datetime

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'secretkey'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SERVER_NAME = 'localhost.test'
    APPLICATION_ROOT = '/'
    PREFERRED_URL_SCHEME = 'http'