import json

import httpx
import pytest
from fastapi.testclient import TestClient

import main

klien = TestClient(main.app)
TEKS_VALID = "Diberitahukan kepada seluruh mahasiswa bahwa pengisian KRS semester ganjil dibuka mulai 1 Agustus."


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
