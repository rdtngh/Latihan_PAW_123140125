"use client";
// TODO 3: textarea, tombol Ringkas (mati saat memuat), teks status dengan perkiraan waktu,
//         tombol Batalkan (AbortController), hasil berlabel "Dibuat AI" yang bisa diedit, pesan galat untuk 502

import { useEffect, useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const MIN = 50;
const MAKS = 4500; // 4000 + 100A, A = 5
const KATEGORI = ["akademik", "kemahasiswaan", "beasiswa", "acara", "layanan", "lainnya"];

async function pesanGalat(res) {
  if (res.status === 422) {
    const data = await res.json().catch(() => null);
    return data?.detail?.[0]?.msg ?? "Masukan tidak valid";
  }
  if (res.status === 502) return "AI gagal memberi ringkasan yang valid, coba lagi";
  if (res.status === 429) {
    const data = await res.json().catch(() => null);
    return data?.detail ?? "Terlalu banyak permintaan, tunggu sebentar";
  }
  return `Terjadi kesalahan di server (HTTP ${res.status})`;
}

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [detik, setDetik] = useState(0);
  const [hasil, setHasil] = useState(null); // { poin: string[], kategori: string }, bisa diedit
  const [galat, setGalat] = useState(null);
  const [info, setInfo] = useState(null);
  const [umpan, setUmpan] = useState(null); // null | "mengirim" | "terkirim" | pesan galat
  const pengendali = useRef(null);

  // detik berjalan selama memuat
  useEffect(() => {
    if (!memuat) return;
    setDetik(0);
    const id = setInterval(() => setDetik((d) => d + 1), 1000);
    return () => clearInterval(id);
  }, [memuat]);

  // batalkan permintaan yang masih berjalan bila halaman ditinggalkan
  useEffect(() => () => pengendali.current?.abort(), []);

  async function ringkas() {
    const ac = new AbortController();
    pengendali.current = ac;
    setMemuat(true);
    setGalat(null);
    setInfo(null);
    setHasil(null);
    setUmpan(null);
    try {
      const res = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: ac.signal,
      });
      if (!res.ok) {
        setGalat(await pesanGalat(res));
        return;
      }
      setHasil(await res.json());
    } catch (err) {
      if (err.name === "AbortError") setInfo("Permintaan dibatalkan");
      else setGalat("Tidak dapat terhubung ke server");
    } finally {
      if (pengendali.current === ac) pengendali.current = null;
      setMemuat(false);
    }
  }

  function batalkan() {
    pengendali.current?.abort();
  }

  async function kirimUmpanBalik(berguna) {
    setUmpan("mengirim");
    try {
      const res = await fetch(`${API}/umpan-balik`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ berguna, kategori: hasil.kategori, jumlah_poin: hasil.poin.length }),
      });
      setUmpan(res.ok ? "terkirim" : "Umpan balik gagal disimpan");
    } catch {
      setUmpan("Tidak dapat terhubung ke server");
    }
  }

  function ubahPoin(i, nilai) {
    setHasil((h) => ({ ...h, poin: h.poin.map((p, j) => (j === i ? nilai : p)) }));
  }

  const terlaluPendek = teks.length < MIN;

  return (
    <main className="wadah">
      <h1>Ringkas pengumuman</h1>

      <label htmlFor="teks">Teks pengumuman</label>
      <textarea
        id="teks"
        rows={10}
        maxLength={MAKS}
        value={teks}
        onChange={(e) => setTeks(e.target.value)}
        placeholder={`Tempel pengumuman di sini (minimal ${MIN} karakter)`}
        disabled={memuat}
      />
      <p className={`penghitung ${terlaluPendek ? "kurang" : ""}`}>
        {teks.length} / {MAKS}
        {terlaluPendek && ` (minimal ${MIN})`}
      </p>

      <div className="aksi">
        <button onClick={ringkas} disabled={memuat || terlaluPendek}>
          Ringkas
        </button>
        {memuat && (
          <button onClick={batalkan} className="batal">
            Batalkan
          </button>
        )}
      </div>

      <div aria-live="polite">
        {memuat && (
          <p className="status">
            Meringkas… perkiraan 5–20 detik ({detik} detik berjalan)
          </p>
        )}
        {info && <p className="status">{info}</p>}
      </div>
      {galat && <p role="alert">{galat}</p>}

      {hasil && (
        <section className="hasil">
          <p>
            <span className="lencana">Dibuat AI</span>{" "}
            <small>periksa sebelum dipakai; semua isian di bawah bisa diedit</small>
          </p>
          {hasil.poin.map((p, i) => (
            <div key={i}>
              <label htmlFor={`poin-${i}`}>Poin {i + 1}</label>
              <textarea id={`poin-${i}`} rows={2} value={p} onChange={(e) => ubahPoin(i, e.target.value)} />
            </div>
          ))}
          <label htmlFor="kategori">Kategori</label>
          <select
            id="kategori"
            value={hasil.kategori}
            onChange={(e) => setHasil((h) => ({ ...h, kategori: e.target.value }))}
          >
            {KATEGORI.map((k) => (
              <option key={k} value={k}>
                {k}
              </option>
            ))}
          </select>

          <div className="umpan">
            {umpan === "terkirim" ? (
              <p className="sukses">Terima kasih atas umpan baliknya.</p>
            ) : (
              <>
                <span>Apakah ringkasan ini membantu?</span>
                <button onClick={() => kirimUmpanBalik(true)} disabled={umpan === "mengirim"}>
                  👍 Berguna
                </button>
                <button onClick={() => kirimUmpanBalik(false)} disabled={umpan === "mengirim"}>
                  👎 Tidak berguna
                </button>
                {umpan && umpan !== "mengirim" && <p role="alert">{umpan}</p>}
              </>
            )}
          </div>
        </section>
      )}
    </main>
  );
}
