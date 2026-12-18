import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()


def database(key: str = "DATABASE_URL"):
    return create_engine(os.environ[key], pool_pre_ping=True, connect_args={"connect_timeout": 3})
