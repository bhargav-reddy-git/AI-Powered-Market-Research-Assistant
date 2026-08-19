import os
import urllib.parse
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

# --- YOUR MYSQL DETAILS ---
DB_USER = "root"
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "competitive_intelligence"
# --------------------------

if not DB_PASSWORD:
    raise ValueError("DB_PASSWORD not found. Did you create a .env file?")

# URL-encode the password to safely handle special characters like '@'
encoded_password = urllib.parse.quote_plus(DB_PASSWORD)

# Create the SQLAlchemy engine for Pandas and MySQL integration
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)