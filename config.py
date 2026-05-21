import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = 'super_secret_key_12345'  # Use a strong random key in real apps
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'instance', 'vehicle_service.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False