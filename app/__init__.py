from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
import os

db = SQLAlchemy()

def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    from app.plugins import load_plugins
    load_plugins(app)

    with app.app_context():
        db.create_all()

    return app 