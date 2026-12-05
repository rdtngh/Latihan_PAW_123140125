import asyncio
import os
from typing import Annotated, Literal
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StringConstraints, ValidationError

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
app = FastAPI(title="API Ringkas")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

# TODO 1: model TeksIn (teks 50 sampai 4000 + 100A karakter) dan Ringkasan (poin 1..3, kategori Literal)
#         POST /ringkas: bila MODE == "tiruan", kembalikan Ringkasan contoh

Kategori = Literal["akademik", "kemahasiswaan", "beasiswa", "acara", "layanan", "lainnya"]
Poin = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class TeksIn(BaseModel):
    teks: str = Field(min_length=50, max_length=4500)  # 4000 + 100A, A = 5


class Ringkasan(BaseModel):
    poin: list[Poin] = Field(min_length=1, max_length=3)
    kategori: Kategori


CONTOH_RINGKASAN = Ringkasan(
    poin=[
        "Ini ringkasan contoh dari mode tiruan, bukan hasil model AI.",
        "Ganti LLM_MODE=sungguhan di .env untuk memanggil model.",
    ],
    kategori="lainnya",
)


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(masukan: TeksIn) -> Ringkasan:
    if MODE == "tiruan":
        await asyncio.sleep(3)  # jeda buatan agar tombol Batal bisa diuji tanpa model
        return CONTOH_RINGKASAN
    raise HTTPException(501, "Mode sungguhan belum diterapkan")

# TODO 2: fungsi async tanya_llm(sistem, isi) dengan httpx ke LLM_BASE_URL/chat/completions,
#         prompt sistem yang meminta JSON, validasi dengan Ringkasan.model_validate_json, 502 bila gagal
