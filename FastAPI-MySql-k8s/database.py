import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

DB_URL = os.getenv("DB_URL", "mysql+pymysql://root:yourpassword@localhost:3306/tododb")
engine = create_engine(DB_URL, pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


def get_db():
    with Session(engine) as session:
        yield session
