import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is missing from environment variables")

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError("DATABASE_URL is missing from environment variables")