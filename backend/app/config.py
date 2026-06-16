import os
from dotenv import load_dotenv

# Path to .env file relative to this file
basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key')
    
    # Render PostgreSQL URL fix (postgres:// -> postgresql://)
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    if SQLALCHEMY_DATABASE_URI and SQLALCHEMY_DATABASE_URI.startswith('postgres://'):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace('postgres://', 'postgresql://', 1)
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default-jwt-secret')
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours in seconds
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    AI_PROVIDER = os.getenv('AI_PROVIDER', 'openai')
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
    
    # Midtrans Config
    MIDTRANS_SERVER_KEY = os.getenv('MIDTRANS_SERVER_KEY', '').strip()
    MIDTRANS_CLIENT_KEY = os.getenv('MIDTRANS_CLIENT_KEY', '').strip()
    MIDTRANS_MERCHANT_ID = os.getenv('MIDTRANS_MERCHANT_ID', '').strip()
    
    # Explicit conversion to boolean, default to False (Sandbox)
    _is_prod = os.getenv('MIDTRANS_IS_PRODUCTION', 'false').strip().lower()
    MIDTRANS_IS_PRODUCTION = (_is_prod == 'true')
    
    print(f"DEBUG CONFIG: MIDTRANS_IS_PRODUCTION={MIDTRANS_IS_PRODUCTION} (from '{_is_prod}')")
    
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max limit

    # Flask-Mail Config
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER')
