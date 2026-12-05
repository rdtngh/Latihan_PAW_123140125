import json

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import database
import main

klien = TestClient(main.app)
TEKS_VALID = "Diberitahukan kepada seluruh mahasiswa bahwa pengisian KRS semester ganjil dibuka mulai 1 Agustus."


@pytest.fixture(autouse=True)
def kosongkan_pembatas():
    """Setiap test mulai dengan kuota 5 permintaan yang masih penuh."""
    main.riwayat_ip.clear()
    yield
    main.riwayat_ip.clear()


@pytest.fixture
def mode_tiruan(monkeypatch):
    monkeypatch.setattr(main, "MODE", "tiruan")


@pytest.fixture
def llm_palsu(monkeypatch):
    """Mode sungguhan, tetapi tanya_llm diganti fungsi palsu sehingga tidak ada panggilan jaringan."""
    monkeypatch.setattr(main, "MODE", "sungguhan")

    def pasang(balasan=None, galat=None):
        async def palsu(sistem: str, isi: str) -> str:
            assert "<pengumuman>" in isi  # teks pengguna harus dibungkus pembatas
            if galat:
                raise galat
            return balasan

        monkeypatch.setattr(main, "tanya_llm", palsu)

    return pasang


def test_teks_terlalu_pendek_422(mode_tiruan):
    r = klien.post("/ringkas", json={"teks": "pendek"})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "string_too_short"


def test_teks_terlalu_panjang_422(mode_tiruan):
    r = klien.post("/ringkas", json={"teks": "a" * 4501})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "string_too_long"


def test_teks_tepat_4500_diterima(mode_tiruan):
    r = klien.post("/ringkas", json={"teks": "a" * 4500})
    assert r.status_code == 200


def test_mode_tiruan_200(mode_tiruan):
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 200
    data = r.json()
    assert 1 <= len(data["poin"]) <= 3
    assert data["kategori"] in {"akademik", "kemahasiswaan", "beasiswa", "acara", "layanan", "lainnya"}


def test_llm_valid_200(llm_palsu):
    llm_palsu(json.dumps({"poin": ["Pengisian KRS dibuka 1 Agustus."], "kategori": "akademik"}))
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 200
    assert r.json() == {"poin": ["Pengisian KRS dibuka 1 Agustus."], "kategori": "akademik"}


def test_llm_bukan_json_502(llm_palsu):
    llm_palsu("Kampus megah berdiri, di bawah langit Lampung...")
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 502
    assert r.json()["detail"] == "Model AI tidak memberi ringkasan yang valid"


def test_llm_kategori_asing_502(llm_palsu):
    llm_palsu(json.dumps({"poin": ["Ada puisi."], "kategori": "puisi"}))
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 502


def test_llm_empat_poin_502(llm_palsu):
    llm_palsu(json.dumps({"poin": ["satu", "dua", "tiga", "empat"], "kategori": "akademik"}))
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 502


def test_llm_tidak_terhubung_502(llm_palsu):
    llm_palsu(galat=httpx.ConnectError("Connection refused"))
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 502
    assert r.json()["detail"] == "Layanan AI tidak dapat dihubungi"


def test_llm_timeout_502(llm_palsu):
    llm_palsu(galat=httpx.ReadTimeout("timeout"))
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 502


# ---------- Pengayaan: pembatas laju 429 ----------

def test_permintaan_keenam_dalam_semenit_429(llm_palsu):
    llm_palsu(json.dumps({"poin": ["Ringkas."], "kategori": "akademik"}))
    kode = [klien.post("/ringkas", json={"teks": TEKS_VALID}).status_code for _ in range(6)]
    assert kode == [200, 200, 200, 200, 200, 429]
    r = klien.post("/ringkas", json={"teks": TEKS_VALID})
    assert r.status_code == 429
    assert "Terlalu banyak permintaan" in r.json()["detail"]
    assert int(r.headers["Retry-After"]) > 0


def test_kuota_pulih_setelah_jendela_lewat(llm_palsu, monkeypatch):
    llm_palsu(json.dumps({"poin": ["Ringkas."], "kategori": "akademik"}))
    jam = [1000.0]
    monkeypatch.setattr(main.time, "monotonic", lambda: jam[0])
    for _ in range(5):
        assert klien.post("/ringkas", json={"teks": TEKS_VALID}).status_code == 200
    assert klien.post("/ringkas", json={"teks": TEKS_VALID}).status_code == 429
    jam[0] += 60  # satu menit kemudian
    assert klien.post("/ringkas", json={"teks": TEKS_VALID}).status_code == 200


# ---------- Pengayaan: umpan balik ke database ----------

@pytest.fixture
def db_uji():
    """SQLite in-memory menggantikan PostgreSQL agar test tidak butuh password."""
    mesin = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    database.Base.metadata.create_all(mesin)

    def get_db_uji():
        with Session(mesin) as db:
            yield db

    main.app.dependency_overrides[database.get_db] = get_db_uji
    yield mesin
    main.app.dependency_overrides.clear()


def test_umpan_balik_tersimpan_201(db_uji):
    r = klien.post("/umpan-balik", json={"berguna": True, "kategori": "akademik", "jumlah_poin": 3})
    assert r.status_code == 201
    assert r.json()["berguna"] is True and r.json()["id"] >= 1
    with Session(db_uji) as db:
        baris = db.scalars(select(database.UmpanBalik)).all()
    assert [(b.berguna, b.kategori, b.jumlah_poin) for b in baris] == [(True, "akademik", 3)]


def test_umpan_balik_tidak_berguna_201(db_uji):
    r = klien.post("/umpan-balik", json={"berguna": False})
    assert r.status_code == 201
    assert r.json()["berguna"] is False


def test_umpan_balik_kategori_asing_422(db_uji):
    r = klien.post("/umpan-balik", json={"berguna": True, "kategori": "puisi"})
    assert r.status_code == 422
