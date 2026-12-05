from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BATAS_BAWAAN = 10  # 5 + A, A = 5


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-30001"])
    nama: str = Field(min_length=3, examples=["Pemrograman Berorientasi Objek"])
    sks: int = Field(ge=1, le=6, examples=[3])


class MatkulOut(BaseModel):
    kode: str
    nama: str
    sks: int

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def sapa(nama: str):
    return {"pesan": f"Halo, {nama}! Selamat belajar FastAPI."}

@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(None, ge=1, le=6),
    batas: int = Query(BATAS_BAWAAN, ge=1),
):
    hasil = DATA if sks is None else [m for m in DATA if m["sks"] == sks]
    return hasil[:batas]

def cari_matkul(kode: str) -> dict | None:
    return next((m for m in DATA if m["kode"] == kode), None)


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    return matkul


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(matkul: MatkulIn):
    if cari_matkul(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {matkul.kode} sudah ada")
    baru = matkul.model_dump()
    DATA.append(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, matkul: MatkulIn):
    lama = cari_matkul(kode)
    if lama is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    if matkul.kode != kode and cari_matkul(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {matkul.kode} sudah ada")
    lama.update(matkul.model_dump())
    return lama


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    DATA.remove(matkul)
