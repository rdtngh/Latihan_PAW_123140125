"""Uji semua endpoint API matkul terhadap basis data PostgreSQL sungguhan.

Data uji selalu memakai kode berawalan IF25-9 dan dihapus sebelum serta sesudah
setiap test, sehingga data asli di krs_123140125 tidak berubah.

Jalankan dari folder Tugas/P12:  python -m pytest -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.database import engine
from app.main import BATAS_BAWAAN, app
from app.models import Matkul

client = TestClient(app)

KUNCI = {"X-Kunci": "rahasia-123140125"}
BARU = {"kode": "IF25-90001", "nama": "Pemrograman Berorientasi Objek", "sks": 3}
TIDAK_ADA = "IF25-99999"


def bersihkan():
    with Session(engine) as db:
        db.execute(delete(Matkul).where(Matkul.kode.like("IF25-9%")))
        db.commit()


def jumlah_di_db() -> int:
    with Session(engine) as db:
        return db.scalar(select(func.count()).select_from(Matkul))


@pytest.fixture(autouse=True)
def data_uji_bersih():
    bersihkan()
    yield
    bersihkan()


def test_beranda():
    r = client.get("/")
    assert r.status_code == 200


# ---------- GET /matkul ----------

def test_daftar_bawaan_maksimal_10():
    assert BATAS_BAWAAN == 10
    kurang = max(0, 12 - jumlah_di_db())  # pastikan total > 10
    for i in range(kurang):
        r = client.post("/matkul", json={"kode": f"IF25-9100{i}", "nama": f"Matkul uji {i}", "sks": 2}, headers=KUNCI)
        assert r.status_code == 201
    assert jumlah_di_db() > 10
    r = client.get("/matkul")
    assert r.status_code == 200
    assert len(r.json()) == 10


def test_daftar_dengan_batas():
    r = client.get("/matkul", params={"batas": 2})
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_daftar_filter_sks():
    r = client.get("/matkul", params={"sks": 2})
    assert r.status_code == 200
    hasil = r.json()
    assert hasil and all(m["sks"] == 2 for m in hasil)
    assert "IF25-21099" in [m["kode"] for m in hasil]  # Kerja Praktik


def test_daftar_bentuk_respons_cocok_untuk_frontend_p11():
    m = client.get("/matkul").json()[0]
    assert {"kode", "nama", "sks"} <= set(m)


def test_daftar_parameter_tidak_valid_422():
    assert client.get("/matkul", params={"sks": "tiga"}).status_code == 422
    assert client.get("/matkul", params={"sks": 7}).status_code == 422
    assert client.get("/matkul", params={"batas": 0}).status_code == 422


# ---------- GET /matkul/{kode} ----------

def test_detail_ada():
    r = client.get("/matkul/IF25-22014")
    assert r.status_code == 200
    assert r.json()["nama"] == "Pengembangan Aplikasi Web"


def test_detail_tidak_ada_404():
    r = client.get(f"/matkul/{TIDAK_ADA}")
    assert r.status_code == 404
    assert TIDAK_ADA in r.json()["detail"]


# ---------- POST /matkul ----------

def test_tambah_201_dan_tersimpan_di_db():
    r = client.post("/matkul", json=BARU | {"deskripsi": "Kelas dan objek"}, headers=KUNCI)
    assert r.status_code == 201
    data = r.json()
    assert data["kode"] == BARU["kode"] and data["deskripsi"] == "Kelas dan objek"
    assert isinstance(data["id"], int)
    # dibaca lewat session lain: benar-benar sudah di-commit
    with Session(engine) as db:
        assert db.scalar(select(Matkul).where(Matkul.kode == BARU["kode"])) is not None


def test_tambah_deskripsi_opsional():
    r = client.post("/matkul", json=BARU, headers=KUNCI)
    assert r.status_code == 201
    assert r.json()["deskripsi"] is None


def test_tambah_kode_kembar_409():
    assert client.post("/matkul", json=BARU, headers=KUNCI).status_code == 201
    r = client.post("/matkul", json=BARU, headers=KUNCI)
    assert r.status_code == 409
    assert r.json()["detail"] == f"Kode {BARU['kode']} sudah ada"


def test_tambah_kode_seed_kembar_409():
    r = client.post("/matkul", json={"kode": "IF25-22014", "nama": "Duplikat", "sks": 3}, headers=KUNCI)
    assert r.status_code == 409


@pytest.mark.parametrize(
    "isian, kolom",
    [
        ({"kode": "XX-1", "nama": "Nama sah", "sks": 3}, "kode"),
        ({"kode": "IF25-90002", "nama": "AB", "sks": 3}, "nama"),
        ({"kode": "IF25-90002", "nama": "Nama sah", "sks": 0}, "sks"),
        ({"kode": "IF25-90002", "nama": "Nama sah", "sks": 7}, "sks"),
    ],
)
def test_tambah_validasi_422(isian, kolom):
    r = client.post("/matkul", json=isian, headers=KUNCI)
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"][-1] == kolom


def test_tambah_tanpa_kunci_401():
    assert client.post("/matkul", json=BARU).status_code == 401
    assert client.post("/matkul", json=BARU, headers={"X-Kunci": "salah"}).status_code == 401


# ---------- PUT /matkul/{kode} ----------

def test_ubah_200():
    client.post("/matkul", json=BARU, headers=KUNCI)
    r = client.put(f"/matkul/{BARU['kode']}", json=BARU | {"sks": 4, "deskripsi": "Diubah"}, headers=KUNCI)
    assert r.status_code == 200
    assert r.json()["sks"] == 4 and r.json()["deskripsi"] == "Diubah"
    assert client.get(f"/matkul/{BARU['kode']}").json()["sks"] == 4


def test_ubah_ganti_kode_200():
    client.post("/matkul", json=BARU, headers=KUNCI)
    r = client.put(f"/matkul/{BARU['kode']}", json=BARU | {"kode": "IF25-90003"}, headers=KUNCI)
    assert r.status_code == 200
    assert client.get(f"/matkul/{BARU['kode']}").status_code == 404
    assert client.get("/matkul/IF25-90003").status_code == 200


def test_ubah_tidak_ada_404():
    r = client.put(f"/matkul/{TIDAK_ADA}", json=BARU, headers=KUNCI)
    assert r.status_code == 404


def test_ubah_ke_kode_yang_sudah_ada_409():
    client.post("/matkul", json=BARU, headers=KUNCI)
    r = client.put(f"/matkul/{BARU['kode']}", json=BARU | {"kode": "IF25-22014"}, headers=KUNCI)
    assert r.status_code == 409


def test_ubah_tanpa_kunci_401():
    assert client.put("/matkul/IF25-22014", json=BARU).status_code == 401


# ---------- DELETE /matkul/{kode} ----------

def test_hapus_204():
    client.post("/matkul", json=BARU, headers=KUNCI)
    r = client.delete(f"/matkul/{BARU['kode']}", headers=KUNCI)
    assert r.status_code == 204
    assert r.content == b""
    assert client.get(f"/matkul/{BARU['kode']}").status_code == 404


def test_hapus_tidak_ada_404():
    assert client.delete(f"/matkul/{TIDAK_ADA}", headers=KUNCI).status_code == 404


def test_hapus_matkul_yang_dipakai_krs_409():
    r = client.delete("/matkul/IF25-22014", headers=KUNCI)
    assert r.status_code == 409
    assert client.get("/matkul/IF25-22014").status_code == 200


def test_hapus_tanpa_kunci_401():
    assert client.delete("/matkul/IF25-22014").status_code == 401


# ---------- CORS untuk frontend P11 ----------

def test_cors_preflight_header_x_kunci():
    r = client.options(
        "/matkul",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-kunci",
        },
    )
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "x-kunci" in r.headers["access-control-allow-headers"].lower()
