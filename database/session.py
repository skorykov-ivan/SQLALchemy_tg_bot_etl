import time
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database.models import Base, Owner, Pet, MedCard, Service, Visit  # ← вот это


class _Singleton(type):
    _instances: dict = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class DBManager(metaclass=_Singleton):

    def __init__(self, db_url: str | None = None):
        url = db_url or os.environ.get(
            "DATABASE_URL",
            "postgresql+psycopg2://vet:vet@localhost:5432/vetdb"
        )
        self.db_url = url
        engine = create_engine(url, pool_pre_ping=True)

        for attempt in range(20):
            try:
                Base.metadata.create_all(engine)
                break
            except Exception as e:
                print(f"DB not ready ({attempt+1}/10), waiting... {e}")
                time.sleep(5)
        else:
            raise RuntimeError("Не удалось подключиться к БД за 30 секунд")

        self._session = Session(engine)

    @property
    def session(self) -> Session:
        return self._session
    