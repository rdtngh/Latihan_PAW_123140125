"use client";

import { useState } from "react";

const KOSONG = { kode: "", nama: "", sks: "" };

export default function FormTambahMatkul({ api, kunci, onBerhasil }) {
  const [isian, setIsian] = useState(KOSONG);
  const [galatKolom, setGalatKolom] = useState({}); // { kode: "...", nama: "...", sks: "..." }
  const [galatUmum, setGalatUmum] = useState("");
  const [sukses, setSukses] = useState("");
  const [mengirim, setMengirim] = useState(false);

  function ubah(e) {
    setIsian({ ...isian, [e.target.name]: e.target.value });
  }

  async function kirim(e) {
    e.preventDefault();
    setGalatKolom({});
    setGalatUmum("");
    setSukses("");
    setMengirim(true);

    try {
      const res = await fetch(api, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Kunci": kunci },
        body: JSON.stringify({ kode: isian.kode, nama: isian.nama, sks: Number(isian.sks) }),
      });
      const data = await res.json();

      if (res.status === 201) {
        setSukses("Mata kuliah berhasil ditambahkan");
        setIsian(KOSONG);
        onBerhasil?.();
      } else if (res.status === 422) {
        const pertama = data.detail[0];
        const kolom = pertama.loc[pertama.loc.length - 1]; // mis. ["body", "sks"] -> "sks"
        if (kolom in KOSONG) {
          setGalatKolom({ [kolom]: pertama.msg });
        } else {
          setGalatUmum(pertama.msg);
        }
      } else if (res.status === 409 || res.status === 401) {
        setGalatUmum(data.detail);
      } else {
        setGalatUmum(`Gagal menambahkan (HTTP ${res.status})`);
      }
    } catch (err) {
      setGalatUmum(`Tidak dapat menghubungi API: ${err.message}`);
    } finally {
      setMengirim(false);
    }
  }

  return (
    <form onSubmit={kirim} className="formulir" noValidate>
      <h2>Tambah mata kuliah</h2>

      <label htmlFor="kode">Kode</label>
      <input id="kode" name="kode" value={isian.kode} onChange={ubah} placeholder="IF25-30001" />
      {galatKolom.kode && <p className="galat">{galatKolom.kode}</p>}

      <label htmlFor="nama">Nama</label>
      <input id="nama" name="nama" value={isian.nama} onChange={ubah} placeholder="Pemrograman Berorientasi Objek" />
      {galatKolom.nama && <p className="galat">{galatKolom.nama}</p>}

      <label htmlFor="sks">SKS</label>
      <input id="sks" name="sks" type="number" value={isian.sks} onChange={ubah} placeholder="3" />
      {galatKolom.sks && <p className="galat">{galatKolom.sks}</p>}

      {galatUmum && <p className="galat" role="alert">{galatUmum}</p>}
      {sukses && <p className="sukses" role="status">{sukses}</p>}

      <button type="submit" disabled={mengirim}>
        {mengirim ? "Mengirim..." : "Tambah"}
      </button>
    </form>
  );
}
