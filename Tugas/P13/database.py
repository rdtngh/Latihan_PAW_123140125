"""Koneksi PostgreSQL P12 (krs_123140125) untuk tabel umpan_balik.

DATABASE_URL dibaca dari .env (password tidak pernah ditulis di kode).
"""
import os
from collections.abc import Iterator
from datetime import datetime

from dotenv import load_dotenv
from fastapi import HTTPException
from sqlalchemy import DateTime, String, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

load_dotenv()
DATABASE_URL = os.environ.get("DATABASE_URL", "")
engine = create_engine(DATABASE_URL, pool_pre_ping=True) if DATABASE_URL else None


class Base(DeclarativeBase):
    pass


class UmpanBalik(Base):
    """Hanya menyimpan penilaian, bukan teks pengumuman, agar data pengguna tidak ikut tersimpan."""

    __tablename__ = "umpan_balik"

    id: Mapped[int] = mapped_column(primary_key=True)
    berguna: Mapped[bool]
    kategori: Mapped[str | None] = mapped_column(String(20))
    jumlah_poin: Mapped[int | None]
    dibuat: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


def buat_tabel() -> None:
    if engine is not None:
        Base.metadata.create_all(engine)


def get_db() -> Iterator[Session]:
    if engine is None:
        raise HTTPException(503, "Database belum dikonfigurasi (DATABASE_URL kosong)")
    with Session(engine) as db:
        yield db
