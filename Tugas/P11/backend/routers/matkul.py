from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field

router = APIRouter(prefix="/matkul", tags=["Mata kuliah"])

BATAS_BAWAAN = 10  # 5 + A, A = 5
KUNCI = "rahasia-123140125"  # rahasia-NIM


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


def cek_kunci(x_kunci: str | None = Header(None, description="Wajib untuk POST, PUT, dan DELETE")):
    """Dependency: tolak permintaan yang tidak membawa header X-Kunci yang benar."""
    if x_kunci != KUNCI:
        raise HTTPException(status_code=401, detail="Header X-Kunci salah atau tidak ada")


def cari_matkul(kode: str) -> dict | None:
    return next((m for m in DATA if m["kode"] == kode), None)


@router.get("", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(None, ge=1, le=6),
    batas: int = Query(BATAS_BAWAAN, ge=1),
):
    hasil = DATA if sks is None else [m for m in DATA if m["sks"] == sks]
    return hasil[:batas]


@router.get("/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    return matkul


@router.post("", response_model=MatkulOut, status_code=201, dependencies=[Depends(cek_kunci)])
def tambah_matkul(matkul: MatkulIn):
    if cari_matkul(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {matkul.kode} sudah ada")
    baru = matkul.model_dump()
    DATA.append(baru)
    return baru


@router.put("/{kode}", response_model=MatkulOut, dependencies=[Depends(cek_kunci)])
def ubah_matkul(kode: str, matkul: MatkulIn):
    lama = cari_matkul(kode)
    if lama is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    if matkul.kode != kode and cari_matkul(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {matkul.kode} sudah ada")
    lama.update(matkul.model_dump())
    return lama


@router.delete("/{kode}", status_code=204, dependencies=[Depends(cek_kunci)])
def hapus_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    DATA.remove(matkul)
