"""Cetak mata kuliah ber-SKS 3, urut nama, memakai SQLAlchemy 2.0.

Jalankan dari folder Tugas/P12:  python coba.py
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul

perintah = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)

with Session(engine) as db:
    hasil = db.scalars(perintah).all()

print(f"Mata kuliah ber-SKS 3 ({len(hasil)} baris):")
for m in hasil:
    print(f"  {m.kode:<11} {m.nama:<35} {m.sks} SKS")
