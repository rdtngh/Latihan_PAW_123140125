"""Tambah satu mata kuliah lalu db.commit() supaya tersimpan permanen.

Aman dijalankan berkali-kali: kalau kodenya sudah ada, penambahan dilewati.
Jalankan dari folder Tugas/P12:  python coba_tambah.py
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul

KODE = "IF25-31001"
NAMA = "Keamanan Perangkat Lunak"
SKS = 3

with Session(engine) as db:
    sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == KODE))
    if sudah_ada:
        print(f"Dilewati: {KODE} sudah ada di basis data (id={sudah_ada.id}).")
    else:
        baru = Matkul(kode=KODE, nama=NAMA, sks=SKS)
        db.add(baru)
        db.commit()  # transaksi disimpan permanen ke disk
        db.refresh(baru)  # ambil id yang dibuat PostgreSQL (SERIAL)
        print(f"Ditambahkan: {baru.kode} {baru.nama} ({baru.sks} SKS), id={baru.id}.")
