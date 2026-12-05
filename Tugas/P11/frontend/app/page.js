"use client";

import { useEffect, useState } from "react";
import FormTambahMatkul from "../components/FormTambahMatkul";
import KartuMatkul from "../components/KartuMatkul";

const API = "http://localhost:8000/matkul";
const KUNCI = "rahasia-123140125"; // header X-Kunci untuk POST, PUT, DELETE (latihan saja)
const BATAS_SKS = 22; // 20 + B, B = 2

export default function Beranda() {
  const [matkul, setMatkul] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [galat, setGalat] = useState(null);
  const [diambil, setDiambil] = useState([]); // daftar kode yang diambil

  async function muat() {
    setGalat(null);
    try {
      const res = await fetch(API);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setMatkul(await res.json());
    } catch (err) {
      setGalat(err.message);
    } finally {
      setMemuat(false);
    }
  }

  useEffect(() => {
    muat();
  }, []);

  const totalSks = matkul
    .filter((m) => diambil.includes(m.kode))
    .reduce((jumlah, m) => jumlah + m.sks, 0);

  const bisaDiambil = (m) => totalSks + m.sks <= BATAS_SKS;
  const batasTercapai = matkul.some((m) => !diambil.includes(m.kode) && !bisaDiambil(m));

  function ambil(kode) {
    setDiambil((lama) => (lama.includes(kode) ? lama.filter((k) => k !== kode) : [...lama, kode]));
  }

  return (
    <main>
      <h1>Mata kuliah</h1>
      <p>
        <strong>Total SKS: {totalSks}</strong> / {BATAS_SKS}
      </p>
      {batasTercapai && <p role="alert">Batas SKS tercapai</p>}

      {memuat && <p>Memuat mata kuliah...</p>}
      {galat && <p role="alert">Gagal memuat mata kuliah dari API ({galat}). Pastikan server FastAPI berjalan di port 8000.</p>}

      {matkul.map((m) => (
        <KartuMatkul
          key={m.kode}
          kode={m.kode}
          nama={m.nama}
          sks={m.sks}
          diambil={diambil.includes(m.kode)}
          bisaDiambil={bisaDiambil(m)}
          onAmbil={() => ambil(m.kode)}
        />
      ))}

      <FormTambahMatkul api={API} kunci={KUNCI} onBerhasil={muat} />
    </main>
  );
}
