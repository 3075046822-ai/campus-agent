from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase,sessionmaker


DATABASE_PATH = Path(__file__).with_name("campus_agent.db")
DATABASE_URL=f"sqlite:///{DATABASE_PATH.as_posix()}"


class Base(DeclarativeBase):
    pass



engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread":False},
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def init_database():
    Base.metadata.create_all(bind=engine)
