import os
from dotenv import load_dotenv

# This line loads the variables from the .env file
load_dotenv()

class Config:
    # 1. Database Connection String
    # It pulls the details from the .env file automatically
    SQLALCHEMY_DATABASE_URI = f"mysql+mysqlconnector://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}"
    
    # 2. Security Settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    
    # 3. File Settings
    # This finds your 'uploads' folder automatically
    # Runtime files must not live in the source tree.  Operators can point these
    # at a dedicated volume; the defaults are safe for local development.
    UPLOAD_FOLDER = os.getenv(
        'UPLOAD_FOLDER',
        os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance', 'uploads')
    )
    PRIVATE_KEY_PATH = os.getenv('PRIVATE_KEY_PATH')
    PUBLIC_KEY_PATH = os.getenv(
        'PUBLIC_KEY_PATH',
        os.path.join(os.path.abspath(os.path.dirname(__file__)), 'crypto', 'public.pem')
    )
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # Limit uploads to 16MB
