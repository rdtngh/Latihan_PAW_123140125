"""Eksperimen: tambah mata kuliah TANPA db.commit().

Di dalam session, data terlihat ada (sudah di-flush ke transaksi yang masih terbuka).
Begitu blok `with` selesai, session ditutup dan transaksi yang belum di-commit
di-rollback, sehingga data tidak pernah tersimpan di basis data.

Jalankan dari folder Tugas/P12:  python coba_tanpa_commit.py
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul

KODE = "IF25-31002"

with Session(engine) as db:
    db.add(Matkul(kode=KODE, nama="Komputasi Awan", sks=3))
    db.flush()  # kirim INSERT ke PostgreSQL, tetapi transaksi belum selesai
    di_dalam = db.scalar(select(Matkul).where(Matkul.kode == KODE))
    print(f"Di dalam session : {di_dalam} (id={di_dalam.id})")
    # sengaja TIDAK memanggil db.commit()

# session sudah ditutup -> rollback; cek lagi lewat session baru
with Session(engine) as db_baru:
    di_luar = db_baru.scalar(select(Matkul).where(Matkul.kode == KODE))
    print(f"Session baru     : {di_luar}")
