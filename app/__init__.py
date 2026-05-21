from flask import Flask
from flask_migrate import Migrate
from app.models import db 

migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    db.init_app(app)
    migrate.init_app(app, db)

    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.user_routes import user_bp
    app.register_blueprint(user_bp)
    
    # admin_bp 
    from app.routes.admin_routes import admin_bp
    app.register_blueprint(admin_bp)

    return app
