import os
from flask import Flask
from flask_cors import CORS
from app.routes.auth import auth_bp, init_oauth

def create_app():
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    template_dir = os.path.join(current_dir, 'templates')
    static_dir = os.path.join(current_dir, 'static')

    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.config.from_object('app.config.Config')

    CORS(app)

    # -----------------
    # Blueprints
    # -----------------
    from app.routes.main import main_bp as main_blueprint
    app.register_blueprint(main_blueprint)

    from app.routes.tutor import tutor_bp
    app.register_blueprint(tutor_bp)

    from app.routes.booking import booking_bp
    app.register_blueprint(booking_bp)

    app.register_blueprint(auth_bp)
    init_oauth(app)

    from app.routes.payment import payment_bp
    app.register_blueprint(payment_bp)
    
    from app.routes.admin import admin_bp
    app.register_blueprint(admin_bp)

    return app