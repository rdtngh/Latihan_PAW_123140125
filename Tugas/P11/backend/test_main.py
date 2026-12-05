import copy

import pytest
from fastapi.testclient import TestClient

from main import app
from routers import matkul as rm
from routers.matkul import BATAS_BAWAAN

client = TestClient(app)

TIDAK_ADA = "IF25-99999"
BARU = {"kode": "IF25-30001", "nama": "Pemrograman Berorientasi Objek", "sks": 3}
KUNCI = {"X-Kunci": "rahasia-123140125"}


@pytest.fixture(autouse=True)
def data_awal():
    """Kembalikan DATA ke isi awal setelah setiap test agar test tidak saling memengaruhi."""
    cadangan = copy.deepcopy(rm.DATA)
    yield
    rm.DATA[:] = cadangan


# ---------- GET /matkul ----------

def test_daftar_bawaan_maksimal_10_item():
    assert BATAS_BAWAAN == 10
    # tambah 8 mata kuliah sehingga total 12, melebihi batas bawaan
    for i in range(8):
        r = client.post("/matkul", json={"kode": f"IF25-4000{i}", "nama": f"Matkul {i}", "sks": 2}, headers=KUNCI)
        assert r.status_code == 201
    assert len(rm.DATA) == 12

    r = client.get("/matkul")
    assert r.status_code == 200
    assert len(r.json()) == 10


def test_daftar_dengan_batas():
    r = client.get("/matkul", params={"batas": 2})
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_daftar_filter_sks():
    r = client.get("/matkul", params={"sks": 3})
    assert r.status_code == 200
    hasil = r.json()
    assert len(hasil) == 3
    assert all(m["sks"] == 3 for m in hasil)

    r = client.get("/matkul", params={"sks": 2})
    assert [m["kode"] for m in r.json()] == ["IF25-21099"]


def test_daftar_sks_bukan_angka_422():
    r = client.get("/matkul", params={"sks": "tiga"})
    assert r.status_code == 422
    galat = r.json()["detail"][0]
    assert galat["loc"] == ["query", "sks"]
    assert galat["type"] == "int_parsing"


# ---------- GET /matkul/{kode} ----------

def test_detail_ada():
    r = client.get("/matkul/IF25-22014")
    assert r.status_code == 200
    assert r.json() == {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3}


def test_detail_tidak_ada_404():
    r = client.get(f"/matkul/{TIDAK_ADA}")
    assert r.status_code == 404
    assert r.json() == {"detail": f"Mata kuliah {TIDAK_ADA} tidak ditemukan"}


# ---------- POST /matkul ----------

def test_tambah_201_lalu_ulang_409():
    r = client.post("/matkul", json=BARU, headers=KUNCI)
    assert r.status_code == 201
    assert r.json() == BARU
    assert client.get(f"/matkul/{BARU['kode']}").status_code == 200

    r = client.post("/matkul", json=BARU, headers=KUNCI)
    assert r.status_code == 409
    assert r.json() == {"detail": f"Kode {BARU['kode']} sudah ada"}


@pytest.mark.parametrize(
    "body, loc, tipe",
    [
        ({"nama": "Tanpa Kode", "sks": 3}, ["body", "kode"], "missing"),
        ({"kode": "abc", "nama": "Kode Salah", "sks": 3}, ["body", "kode"], "string_pattern_mismatch"),
        ({"kode": "IF25-30002", "nama": "AB", "sks": 3}, ["body", "nama"], "string_too_short"),
        ({"kode": "IF25-30003", "nama": "SKS Salah", "sks": 9}, ["body", "sks"], "less_than_equal"),
    ],
    ids=["kode-hilang", "kode-abc", "nama-AB", "sks-9"],
)
def test_tambah_body_salah_422(body, loc, tipe):
    jumlah_awal = len(rm.DATA)
    r = client.post("/matkul", json=body, headers=KUNCI)
    assert r.status_code == 422
    galat = r.json()["detail"][0]
    assert galat["loc"] == loc
    assert galat["type"] == tipe
    assert len(rm.DATA) == jumlah_awal


# ---------- PUT /matkul/{kode} ----------

def test_ubah_200():
    ubah = {"kode": "IF25-21099", "nama": "Kerja Praktik Lapangan", "sks": 3}
    r = client.put("/matkul/IF25-21099", json=ubah, headers=KUNCI)
    assert r.status_code == 200
    assert r.json() == ubah
    assert client.get("/matkul/IF25-21099").json() == ubah


def test_ubah_tidak_ada_404():
    r = client.put(f"/matkul/{TIDAK_ADA}", json={"kode": TIDAK_ADA, "nama": "Tidak Ada", "sks": 3}, headers=KUNCI)
    assert r.status_code == 404
    assert r.json() == {"detail": f"Mata kuliah {TIDAK_ADA} tidak ditemukan"}


def test_ubah_kode_bentrok_409():
    r = client.put("/matkul/IF25-21099", json={"kode": "IF25-22014", "nama": "Bentrok", "sks": 3}, headers=KUNCI)
    assert r.status_code == 409
    assert r.json() == {"detail": "Kode IF25-22014 sudah ada"}


# ---------- DELETE /matkul/{kode} ----------

def test_hapus_204():
    client.post("/matkul", json=BARU, headers=KUNCI)
    r = client.delete(f"/matkul/{BARU['kode']}", headers=KUNCI)
    assert r.status_code == 204
    assert r.content == b""
    assert client.get(f"/matkul/{BARU['kode']}").status_code == 404


def test_hapus_tidak_ada_404():
    r = client.delete(f"/matkul/{TIDAK_ADA}", headers=KUNCI)
    assert r.status_code == 404
    assert r.json() == {"detail": f"Mata kuliah {TIDAK_ADA} tidak ditemukan"}


# ---------- Pengayaan: header X-Kunci ----------

@pytest.mark.parametrize("headers", [{}, {"X-Kunci": "salah"}], ids=["tanpa-kunci", "kunci-salah"])
@pytest.mark.parametrize(
    "metode, url, body",
    [
        ("POST", "/matkul", BARU),
        ("PUT", "/matkul/IF25-21099", {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 3}),
        ("DELETE", "/matkul/IF25-21099", None),
    ],
    ids=["POST", "PUT", "DELETE"],
)
def test_tulis_tanpa_kunci_benar_401(metode, url, body, headers):
    salinan = copy.deepcopy(rm.DATA)
    r = client.request(metode, url, json=body, headers=headers)
    assert r.status_code == 401
    assert r.json() == {"detail": "Header X-Kunci salah atau tidak ada"}
    assert rm.DATA == salinan  # data tidak berubah


def test_kunci_diperiksa_sebelum_validasi_body():
    r = client.post("/matkul", json={"kode": "abc"})
    assert r.status_code == 401


def test_baca_tidak_butuh_kunci():
    assert client.get("/matkul").status_code == 200
    assert client.get("/matkul/IF25-22014").status_code == 200


def test_router_prefix_dan_tag():
    skema = client.get("/openapi.json").json()
    for path in ("/matkul", "/matkul/{kode}"):
        for operasi in skema["paths"][path].values():
            assert operasi["tags"] == ["Mata kuliah"]


# ---------- lain-lain ----------

def test_halo():
    r = client.get("/halo/Radit")
    assert r.status_code == 200
    assert r.json() == {"pesan": "Halo, Radit! Selamat belajar FastAPI."}


def test_cors_localhost_3000():
    r = client.get("/matkul", headers={"Origin": "http://localhost:3000"})
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"

    r = client.get("/matkul", headers={"Origin": "http://localhost:5173"})
    assert "access-control-allow-origin" not in r.headers
