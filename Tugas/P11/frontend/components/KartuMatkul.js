import styles from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks, diambil = false, bisaDiambil = true, onAmbil }) {
  return (
    <article className={`${styles.kartu} ${diambil ? styles.diambil : ""}`}>
      <h2 className={styles.nama}>{nama}</h2>
      <p className={styles.info}>
        {kode} · {sks} SKS
      </p>
      {onAmbil && (
        <button type="button" onClick={onAmbil} disabled={!diambil && !bisaDiambil}>
          {diambil ? "Batal ambil" : "Ambil mata kuliah"}
        </button>
      )}
    </article>
  );
}
