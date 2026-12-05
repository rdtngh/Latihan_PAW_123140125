# Tugas P12: Basis Data PostgreSQL

Raditya Alrasyid Nugroho, 123140125 (A = 5, B = 2).

API KRS dari P11 dipindah dari list Python ke PostgreSQL (`krs_123140125`) memakai SQLAlchemy 2.0, dengan migrasi Alembic.

## Isi folder

| Berkas | Isi |
|---|---|
| `schema.sql`, `seed.sql` | Tabel `mahasiswa`, `matkul`, `krs` beserta data awal (dari starter) |
| `query.sql` | Soal 1.1, 1.2, 2.1, 2.2 |
| `app/database.py` | `engine`, `Base`, dependency `get_db()` |
| `app/models.py` | Model `Matkul` |
| `app/main.py` | API FastAPI: GET, POST, PUT, DELETE `/matkul` |
| `coba.py` | Matkul ber-SKS 3 urut nama lewat `select()` |
| `coba_tambah.py` | Tambah matkul dengan `db.commit()` (data permanen) |
| `coba_tanpa_commit.py` | Tambah matkul tanpa `db.commit()` (data hilang, rollback) |
| `alembic/versions/` | Migrasi `0001_matkul` (tabel matkul) dan `30ad9805b117` (kolom deskripsi) |
| `test_main.py` | 27 test TestClient terhadap basis data sungguhan |

## Menjalankan

Semua perintah dijalankan dari folder `Tugas/P12` di PowerShell.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env        # lalu isi password di .env

psql -U radit -d krs_123140125 -h localhost -f schema.sql
psql -U radit -d krs_123140125 -h localhost -f seed.sql
alembic stamp 0001_matkul          # tabel matkul sudah dibuat schema.sql
alembic upgrade head               # tambah kolom deskripsi

fastapi dev app/main.py            # http://127.0.0.1:8000/docs
python -m pytest -v                # 27 test
```

Folder `app/` wajib punya `__init__.py` (berkas kosong). Tanpa berkas itu, `fastapi dev app/main.py` mengimpor `main.py` sebagai modul lepas dan gagal dengan `ModuleNotFoundError: No module named 'app'`.

## Endpoint

| Metode | Path | Header `X-Kunci` | Status |
|---|---|---|---|
| GET | `/matkul?sks=&batas=10` | tidak | 200, 422 |
| GET | `/matkul/{kode}` | tidak | 200, 404 |
| POST | `/matkul` | wajib | 201, 401, 409, 422 |
| PUT | `/matkul/{kode}` | wajib | 200, 401, 404, 409, 422 |
| DELETE | `/matkul/{kode}` | wajib | 204, 401, 404, 409 (masih dipakai di `krs`) |

Header: `X-Kunci: rahasia-123140125`, sama dengan P11.

## Bukti data permanen setelah restart (Soal 3.2)

### Langkah

1. Nyalakan server: `fastapi dev app/main.py`.
2. Buka http://127.0.0.1:8000/docs, buka **POST /matkul**, lalu klik **Try it out**.
3. Isi kolom header `x-kunci` dengan `rahasia-123140125`, isi body berikut, lalu **Execute**. Responsnya harus `201`.
   ```json
   {"kode": "IF25-31002", "nama": "Komputasi Awan", "sks": 3, "deskripsi": "Ditambah lewat API untuk bukti restart"}
   ```
4. Matikan server dengan `Ctrl+C` di terminal.
5. Nyalakan lagi: `fastapi dev app/main.py`.
6. Di `/docs`, jalankan **GET /matkul/{kode}** dengan `IF25-31002`. Responsnya `200` dan datanya masih ada.

### Hasil

```
### POST /matkul
{"id":21,"kode":"IF25-31002","nama":"Komputasi Awan","sks":3,"deskripsi":"Ditambah lewat API untuk bukti restart"}
HTTP 201

### Server dimatikan
[server mati: koneksi ke :8000 ditolak]

### Server dinyalakan lagi, GET /matkul/IF25-31002
{"id":21,"kode":"IF25-31002","nama":"Komputasi Awan","sks":3,"deskripsi":"Ditambah lewat API untuk bukti restart"}
HTTP 200

### POST ulang dengan kode yang sama
{"detail":"Kode IF25-31002 sudah ada"}
HTTP 409
```

Di P11, data disimpan di list Python (`DATA`) di memori proses, jadi hilang setiap server dimatikan. Di P12, `db.commit()` menulis data ke PostgreSQL, yang menyimpannya di disk terpisah dari proses FastAPI. Karena itu data tetap ada setelah server dinyalakan ulang.

`id` bernilai 21, bukan 7, karena sequence `SERIAL` tidak ikut mundur saat transaksi di-rollback (`coba_tanpa_commit.py`) atau saat baris dihapus (data uji `test_main.py`).

## Frontend P11 dengan API P12

Halaman Next.js P11 (`Tugas/P11/frontend`) dipakai tanpa diubah.

1. Terminal 1, di `Tugas/P12`: `fastapi dev app/main.py`
2. Terminal 2, di `Tugas/P11/frontend`: `npm run dev`
3. Buka http://localhost:3000. Daftar matkul diambil dari PostgreSQL. Tambah matkul lewat formulir, lalu muat ulang halaman: matkul baru tetap tampil.

Pemeriksaan permintaan yang dikirim halaman P11 (Origin `http://localhost:3000`):

```
GET http://localhost:3000/ -> HTTP 200   (h1 "Mata kuliah", formulir "Tambah mata kuliah")

GET /matkul                    -> 200, access-control-allow-origin: http://localhost:3000, 7 matkul
OPTIONS /matkul (preflight)    -> 200, access-control-allow-headers: content-type,x-kunci
POST /matkul (formulir)        -> 201 {"id":22,"kode":"IF25-99001","nama":"Uji Formulir P11","sks":2,"deskripsi":null}
POST kode kembar               -> 409 {"detail":"Kode IF25-99001 sudah ada"}
POST sks = 9                   -> 422 loc ["body","sks"], "Input should be less than or equal to 6"
```

Bentuk respons tetap `{kode, nama, sks}` seperti di P11 (ditambah `id` dan `deskripsi` yang diabaikan frontend), dan pesan galat tetap di `detail`. Karena itu `page.js` dan `FormTambahMatkul.js` tidak perlu diubah. `allow_headers=["*"]` wajib dipertahankan: tanpanya preflight untuk header `X-Kunci` ditolak browser dan formulir gagal dengan galat CORS.
