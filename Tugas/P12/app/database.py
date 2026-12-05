import os
from collections.abc import Iterator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    """Dependency FastAPI: satu Session per request.

    `with` menjamin session ditutup setelah request selesai (juga saat error).
    Perubahan yang belum di-commit akan di-rollback ketika session ditutup.
    """
    with Session(engine) as db:
        yield db
