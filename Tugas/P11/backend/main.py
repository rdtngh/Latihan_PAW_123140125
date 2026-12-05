from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

BATAS_BAWAAN = 10  # 5 + A, A = 5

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

@app.get("/matkul")
def daftar_matkul(
    sks: int | None = Query(None, ge=1, le=6),
    batas: int = Query(BATAS_BAWAAN, ge=1),
):
    hasil = DATA if sks is None else [m for m in DATA if m["sks"] == sks]
    return hasil[:batas]

def cari_matkul(kode: str) -> dict | None:
    return next((m for m in DATA if m["kode"] == kode), None)


@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    return matkul

# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
