# Tugas Praktikum P11: FastAPI

Raditya Alrasyid Nugroho, NIM 123140125 (A = 5, B = 2).

API mata kuliah dengan FastAPI di `backend/`, dan halaman KRS Next.js (dari P7) di `frontend/` yang mengambil data dari API tersebut.

## Menjalankan backend (port 8000)

```bash
cd Tugas/P11/backend
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Git Bash:             source .venv/Scripts/activate
# Linux/macOS:          source .venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py
```

Dokumentasi interaktif: http://localhost:8000/docs

Endpoint mata kuliah ada di `backend/routers/matkul.py`. `POST`, `PUT`, dan `DELETE /matkul` wajib membawa header `X-Kunci: rahasia-123140125`; tanpa header itu (atau bila salah) API membalas 401. Di `/docs`, isi kolom `x-kunci` pada endpoint tersebut.

Menjalankan test:

```bash
pytest -v
```

## Menjalankan frontend (port 3000)

Jalankan backend lebih dulu, lalu di terminal lain:

```bash
cd Tugas/P11/frontend
npm install
npm run dev
```

Buka http://localhost:3000.
