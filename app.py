from flask import Flask, redirect, url_for
from dotenv import load_dotenv
import os
from routes.analytics import analytics_bp
from db import mysql, bcrypt
from routes.auth import auth_bp
from routes.register import register_bp
from routes.nutrition import nutrition_bp
from routes.water import water_bp
from routes.sleep import sleep_bp

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY']        = os.getenv('SECRET_KEY')
    app.config['MYSQL_HOST']        = os.getenv('MYSQL_HOST')
    app.config['MYSQL_USER']        = os.getenv('MYSQL_USER')
    app.config['MYSQL_PASSWORD']    = os.getenv('MYSQL_PASSWORD')
    app.config['MYSQL_DB']          = os.getenv('MYSQL_DB')
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

    mysql.init_app(app)
    bcrypt.init_app(app)

    # Redirect root to login
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))

    app.register_blueprint(auth_bp)
    app.register_blueprint(register_bp)
    app.register_blueprint(nutrition_bp)
    app.register_blueprint(water_bp)
    app.register_blueprint(sleep_bp)
    app.register_blueprint(analytics_bp)
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)