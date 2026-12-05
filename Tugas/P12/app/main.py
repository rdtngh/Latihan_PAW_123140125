from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul

BATAS_BAWAAN = 10  # 5 + A, A = 5
KUNCI = "rahasia-123140125"  # rahasia-NIM, sama dengan P11

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])


# ---------- Skema Pydantic ----------

class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-30001"])
    nama: str = Field(min_length=3, examples=["Pemrograman Berorientasi Objek"])
    sks: int = Field(ge=1, le=6, examples=[3])
    deskripsi: str | None = Field(None, examples=["Membahas kelas, objek, dan pewarisan."])


class MatkulOut(BaseModel):
    # from_attributes: Pydantic boleh membaca atribut objek SQLAlchemy (m.kode),
    # bukan hanya kunci dict (m["kode"]).
    model_config = ConfigDict(from_attributes=True)

    id: int
    kode: str
    nama: str
    sks: int
    deskripsi: str | None = None


# ---------- Dependency ----------

def cek_kunci(x_kunci: str | None = Header(None, description="Wajib untuk POST, PUT, dan DELETE")):
    """Tolak permintaan yang tidak membawa header X-Kunci yang benar (sama dengan P11)."""
    if x_kunci != KUNCI:
        raise HTTPException(status_code=401, detail="Header X-Kunci salah atau tidak ada")


def cari_matkul(db: Session, kode: str) -> Matkul | None:
    return db.scalar(select(Matkul).where(Matkul.kode == kode))


def ambil_atau_404(db: Session, kode: str) -> Matkul:
    matkul = cari_matkul(db, kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    return matkul


def simpan(db: Session, kode: str) -> None:
    """Commit; kalau PostgreSQL menolak karena kode kembar (UNIQUE), balas 409.

    Pengecekan cari_matkul() di endpoint sudah menangani kasus biasa. Blok ini
    menjaga kasus dua permintaan dengan kode sama yang datang hampir bersamaan.
    """
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=f"Kode {kode} sudah ada")


# ---------- Endpoint ----------

@app.get("/")
def beranda():
    return {"pesan": "API KRS dengan PostgreSQL berjalan"}


@app.get("/matkul", response_model=list[MatkulOut], tags=["Mata kuliah"])
def daftar_matkul(
    sks: int | None = Query(None, ge=1, le=6),
    batas: int = Query(BATAS_BAWAAN, ge=1),
    db: Session = Depends(get_db),
):
    perintah = select(Matkul).order_by(Matkul.id).limit(batas)
    if sks is not None:
        perintah = perintah.where(Matkul.sks == sks)
    return db.scalars(perintah).all()


@app.get("/matkul/{kode}", response_model=MatkulOut, tags=["Mata kuliah"])
def detail_matkul(kode: str, db: Session = Depends(get_db)):
    return ambil_atau_404(db, kode)


@app.post("/matkul", response_model=MatkulOut, status_code=201, dependencies=[Depends(cek_kunci)], tags=["Mata kuliah"])
def tambah_matkul(data: MatkulIn, db: Session = Depends(get_db)):
    if cari_matkul(db, data.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {data.kode} sudah ada")
    baru = Matkul(**data.model_dump())
    db.add(baru)
    simpan(db, data.kode)
    db.refresh(baru)  # ambil id buatan PostgreSQL
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut, dependencies=[Depends(cek_kunci)], tags=["Mata kuliah"])
def ubah_matkul(kode: str, data: MatkulIn, db: Session = Depends(get_db)):
    matkul = ambil_atau_404(db, kode)
    if data.kode != kode and cari_matkul(db, data.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {data.kode} sudah ada")
    for kolom, nilai in data.model_dump().items():
        setattr(matkul, kolom, nilai)
    simpan(db, data.kode)
    db.refresh(matkul)
    return matkul


@app.delete("/matkul/{kode}", status_code=204, dependencies=[Depends(cek_kunci)], tags=["Mata kuliah"])
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = ambil_atau_404(db, kode)
    db.delete(matkul)
    try:
        db.commit()
    except IntegrityError:
        # matkul masih dipakai di tabel krs (foreign key tanpa ON DELETE CASCADE)
        db.rollback()
        raise HTTPException(status_code=409, detail=f"Mata kuliah {kode} masih dipakai di KRS dan tidak dapat dihapus")
    return Response(status_code=204)
