import os
import stat
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt

# These imports must match your folder and variable names exactly
from config import Config
from database.db import db, ensure_file_storage_schema
from auth.auth_routes import auth_bp
from files.file_routes import file_bp
from attack_simulation.attack_routes import attack_bp
from logs.log_routes import log_bp

def create_app():
    app = Flask(__name__)
    
    # 1. Load Configuration
    app.config.from_object(Config)
    _validate_security_configuration(app)
    
    # 2. Initialize Extensions
    CORS(app)
    db.init_app(app)
    JWTManager(app)
    Bcrypt(app)

    # 3. Register Blueprints (The "Links" to your folders)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(file_bp, url_prefix='/files')
    app.register_blueprint(attack_bp, url_prefix='/attacks')
    app.register_blueprint(log_bp, url_prefix='/logs')

    # 4. Create Tables Automatically
    with app.app_context():
        db.create_all()
        ensure_file_storage_schema()

    return app


def _validate_security_configuration(app):
    """Fail early rather than silently running with missing or exposed key data."""
    if not app.config['JWT_SECRET_KEY']:
        raise RuntimeError('JWT_SECRET_KEY must be set in the environment')
    private_key = app.config['PRIVATE_KEY_PATH']
    if not private_key or not os.path.isfile(private_key):
        raise RuntimeError('PRIVATE_KEY_PATH must point to a private key outside the repository')
    if os.name != 'nt' and stat.S_IMODE(os.stat(private_key).st_mode) & 0o077:
        raise RuntimeError('Private key permissions must be 0600 or stricter')
    if not os.path.isfile(app.config['PUBLIC_KEY_PATH']):
        raise RuntimeError('PUBLIC_KEY_PATH must point to an existing public key')
    os.makedirs(app.config['UPLOAD_FOLDER'], mode=0o700, exist_ok=True)

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
