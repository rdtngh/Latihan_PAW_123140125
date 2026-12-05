-- Tugas Praktikum P12 - PostgreSQL
-- Raditya Alrasyid Nugroho (123140125)
-- A = 5 (digit terakhir NIM), B = 2 (digit kedua dari belakang)
-- Jalankan: psql -U radit -d krs_123140125 -h localhost -f query.sql
-- ON CONFLICT DO NOTHING membuat file ini aman dijalankan ulang.

-- =====================================================================
-- Soal 1.1 Data diri
-- =====================================================================

-- 1.1a Tambahkan diri sendiri ke tabel mahasiswa
INSERT INTO mahasiswa (nim, nama)
VALUES ('123140125', 'Raditya Alrasyid Nugroho')
ON CONFLICT (nim) DO NOTHING;

-- 1.1b Ambil 3 + (A mod 3) = 3 + (5 mod 3) = 5 mata kuliah di semester 3.
--      id mahasiswa dan id matkul dicari lewat subquery berdasarkan NIM dan kode,
--      bukan angka id yang ditulis langsung.
INSERT INTO krs (mahasiswa_id, matkul_id, semester)
VALUES
  ((SELECT id FROM mahasiswa WHERE nim = '123140125'), (SELECT id FROM matkul WHERE kode = 'IF25-22014'), 3),
  ((SELECT id FROM mahasiswa WHERE nim = '123140125'), (SELECT id FROM matkul WHERE kode = 'IF25-22017'), 3),
  ((SELECT id FROM mahasiswa WHERE nim = '123140125'), (SELECT id FROM matkul WHERE kode = 'IF25-21012'), 3),
  ((SELECT id FROM mahasiswa WHERE nim = '123140125'), (SELECT id FROM matkul WHERE kode = 'IF25-21020'), 3),
  ((SELECT id FROM mahasiswa WHERE nim = '123140125'), (SELECT id FROM matkul WHERE kode = 'IF25-21099'), 3)
ON CONFLICT DO NOTHING;

-- 1.1c Cek hasil: KRS semester 3 milik saya
SELECT m.nim, mk.kode, mk.nama, mk.sks, k.semester
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
WHERE m.nim = '123140125' AND k.semester = 3
ORDER BY mk.kode;

-- =====================================================================
-- Soal 1.2 Tanya data
-- =====================================================================

-- 1.2a Mata kuliah ber-SKS 3, urut nama
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;

-- 1.2b SELECT sebelum UPDATE
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21020';

-- 1.2c UPDATE dengan WHERE: hanya baris Jaringan Komputer yang berubah (3 -> 4)
UPDATE matkul SET sks = 4 WHERE kode = 'IF25-21020';

-- 1.2d SELECT sesudah UPDATE
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21020';

-- 1.2e Kembalikan nilai semula (4 -> 3) supaya data seed tetap utuh,
--      lalu SELECT untuk memastikan nilainya sudah kembali
UPDATE matkul SET sks = 3 WHERE kode = 'IF25-21020';
SELECT kode, nama, sks FROM matkul WHERE kode = 'IF25-21020';

-- =====================================================================
-- Soal 2.1 KRS lengkap: JOIN tiga tabel untuk semester 3
-- =====================================================================
SELECT m.nama AS mahasiswa, mk.nama AS matkul, mk.sks
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
WHERE k.semester = 3
ORDER BY m.nama, mk.nama;

-- =====================================================================
-- Soal 2.2 Rekap total SKS per mahasiswa
-- =====================================================================

-- 2.2a Versi tugas: total SKS di atas 6
SELECT m.nim, m.nama, SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
GROUP BY m.id, m.nim, m.nama
HAVING SUM(mk.sks) > 6
ORDER BY total_sks DESC;

-- 2.2b Versi hands-on: total SKS di atas 6 + B = 6 + 2 = 8
SELECT m.nim, m.nama, SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
GROUP BY m.id, m.nim, m.nama
HAVING SUM(mk.sks) > 6 + 2
ORDER BY total_sks DESC;
