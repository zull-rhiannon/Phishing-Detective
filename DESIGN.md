# PhisX (Phishing Detective): Panduan UI, UX, dan Teknis

Aplikasi web edukasi berbasis gamifikasi untuk melatih pengguna mengenali pesan dan link phishing lewat simulasi interaktif. Proyek Mini PBL, Politeknik Negeri Batam, kelompok K01.

Dokumen ini adalah acuan supaya setiap halaman konsisten. Kalau tampilan di kode berubah, perbarui dokumen ini juga.

---

## Bagian A. Teknis

| Bagian | Yang dipakai |
|---|---|
| Bahasa dan framework | Python, Streamlit (`layout="wide"`) |
| Tampilan | HTML dan CSS lewat `st.markdown(..., unsafe_allow_html=True)`, SVG buatan sendiri |
| Pindah halaman | `st.session_state.step`: `home` → `nama` → `langkah` → `email` → `login` (opsional) → `feedback` → `end` |
| Data soal | `data/scenarios.json` |
| Log hasil | `logs/results.log` (tanpa nama, hanya ID sesi acak) |
| File utama | `app.py` (sudah berisi animasi). `animasi.py` adalah salinan terpisah untuk merevisi animasi |
| Draft per halaman | folder `draft/` (`halaman_utama.py`, `halaman_nama.py`, `halaman_langkahkerja.py`). Jangan beri nama folder `pages/`, karena Streamlit akan menjadikannya menu sidebar |
| Cara menjalankan | `cd ~/Phishing-Detective`, aktifkan venv, lalu `streamlit run app.py` |

### Catatan teknis Streamlit
- Teks tombol ada di dalam `<p>`, jadi gaya tombol menargetkan `.stButton > button *`.
- Tombol ditengahkan dengan `[data-testid="stElementContainer"]:has(.stButton)`.
- `st.container(key="x")` menghasilkan class `st-key-x`, dipakai untuk memberi gaya per bagian.
- Kolom teks: Streamlit lama memakai `div[data-baseweb="input"]`, Streamlit baru memakai `[data-testid="stTextInputRootElement"]`. Tulis keduanya.
- Blok HTML di `st.markdown` tidak boleh punya baris kosong atau indentasi 4 spasi.
- Semua CSS satu halaman dipasang dalam satu `st.markdown` supaya tidak menambah jarak kosong.
- Animasi tidak jalan kalau "Animation effects" di Windows dimatikan.

---

## Bagian B. UI (tampilan)

### B1. Font (Google Fonts)

```css
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Montserrat:wght@800;900&display=swap');
```

| Font | Dipakai untuk | Ukuran dan berat |
|---|---|---|
| Montserrat | Judul besar (`glowtitle`), huruf kotak tebal | `clamp(28px, 3vw, 40px)`, berat 900 |
| Space Grotesk | Logo PHISX, K01, teks tombol, nama di ID card | logo 24px, K01 22px, tombol 18px, berat 700 |
| Plus Jakarta Sans | Semua teks biasa (kalimat, keterangan, isi pesan) | isi 18px berat 500, keterangan 13–15px |
| JetBrains Mono | Label kecil, penanda langkah, ID sesi, nomor | 12px berat 500, ID sesi 16px berat 700 |

Aturan: judul besar memakai Montserrat, teks biasa memakai Plus Jakarta Sans. Font Orbitron, Rajdhani, dan font pixel sudah tidak dipakai.

### B2. Warna

| Peran | Kode |
|---|---|
| Latar halaman | `#0B1120` + cahaya hijau tipis di atas |
| Panel dan kartu | `#131C31` |
| Kolom input | `#1E293B` |
| Garis pemisah dan border panel | `#293548` |
| Teks utama | `#F8FAFC` |
| Teks isi | `#CBD5E1` |
| Teks sekunder | `#94A3B8` |
| Hijau utama (aksen, tombol, judul) | `#2EE59D` |
| Hijau hover / ditekan | `#10B981` / `#0EA371` |
| Hijau status "aman/benar" | `#34D399` |
| Biru neon (K01, ID sesi, langkah aktif) | `#38BDF8` |
| Putih neon (border ID card, panel ilustrasi, kolom nama) | `#F8FAFC` dengan glow |
| Avatar agen | `#CBD5E1` (lingkaran tetap hijau) |
| Merah (salah, phishing, error) | `#F87171` |
| Kuning (peringatan, menunggu, terlewat) | `#FBBF24` |
| Teks di atas tombol hijau | `#0B1120` |

Makna warna: hijau = benar, aman, aksi utama. Merah = salah atau phishing. Kuning = peringatan. Biru = informasi dan identitas.

### B3. Komponen

- **Header:** logo PHISX hijau neon di kiri, **K01** biru neon di tengah, "PHISHING DETECTIVE" (JetBrains Mono) di kanan, garis bawah tipis `#293548`.
- **Penanda langkah:** `01 NAMA — 02 LANGKAH KERJA — 03 SIMULASI — 04 HASIL`. Langkah aktif biru, langkah selesai hijau dengan ✓.
- **Judul halaman:** class `phisx-title glowtitle`, rata tengah, dengan kursor `_` yang berkedip di halaman tertentu.
- **Tombol utama:** hijau `#2EE59D`, minimal 260 x 60px, radius 14px, teks Space Grotesk 18px. Lebar penuh di dalam kartu.
- **Tombol sekunder ("← Kembali", "← Ganti nama"):** hanya teks abu-abu, menjadi biru saat hover.
- **Tombol nonaktif:** latar `#1E293B`, garis putus-putus, teks abu-abu, tanpa animasi.
- **Panel/kartu:** latar `#131C31`, border `#293548`, radius 20–24px.
- **ID card agen:** lebar maksimal 260px, border putih neon, tergantung di tali. Isinya: PHISX AGENT, avatar, nama, status ("Menunggu nama" kuning atau "Terdaftar" hijau), dan ID sesi (biru, berisi "-" sebelum nama diisi).
- **Kolom nama:** latar `#1E293B`, border putih neon, tinggi 56px. Border merah dan bergetar saat nama kosong.
- **Pop-up langkah kerja:** lebar maksimal 620px di tengah layar, latar belakang diblur. Judul "LANGKAH KERJA", daftar langkah bernomor yang bisa digulir, kotak centang persetujuan, dan tombol MULAI SIMULASI.

### B4. Tata letak

- Kontainer maksimal 1100px, padding samping 3rem, rata tengah.
- **Beranda:** header, judul, panel ilustrasi (maksimal 760px, border putih neon), kalimat ajakan, tombol START, keterangan kecil.
- **Halaman nama:** dua kolom (rasio 1 : 1.25). ID card di kiri, kartu form nama di kanan.
- **Simulasi (rencana):** ID card di kiri pada posisi yang sama dengan halaman nama, area simulasi di kanan.

### B5. Animasi

| Elemen | Efek | Durasi |
|---|---|---|
| Latar | Garis kotak 56px bergerak ke samping | 6 dtk |
| Logo PHISX | Berkedip pelan (`flicker`) | 5 dtk |
| K01 | Glow biru berdenyut | 3 dtk |
| Judul | Kilau menyapu huruf + glow berdenyut | 4 dtk dan 3 dtk |
| Tombol hijau | Glow berdenyut + kilau putih lewat | 2,4 dtk dan 2,8 dtk |
| Ilustrasi beranda | Kail bergoyang, ikan naik turun, aura berdenyut, cahaya lewat panel | 3–5,5 dtk |
| Masuk halaman (beranda dan nama) | ID card jatuh lalu berayun, judul memudar, form meluncur dari kanan, kilau hijau di atas halaman | 0,8–1,9 dtk, sekali |
| Kolom nama kosong | Getar ke kiri-kanan | 0,45 dtk |
| Border pop-up langkah kerja | Cahaya hijau-biru berputar | 4 dtk |

Aturan animasi:
- Animasi masuk diputar setiap kali pindah halaman, tetapi tidak diputar ulang saat halaman yang sama dimuat ulang (misalnya saat MASUK ditekan dengan nama kosong).
- Halaman simulasi **tidak** memakai animasi jatuh ID card. Cukup tanpa animasi atau muncul memudar.

---

## Bagian C. UX (pengalaman pengguna)

### C1. Alur pengguna

1. **Beranda:** pengguna menekan START.
2. **Halaman nama:** pengguna mengisi nama, lalu menekan MASUK. Nama kosong memunculkan pesan error merah dan kolom bergetar. Setelah berhasil, ID card menampilkan nama dan ID sesi, lalu muncul tombol LANJUT dan "← Ganti nama".
3. **Pop-up langkah kerja:** pesan pertama tampil diblur di belakang. Tombol MULAI SIMULASI baru aktif setelah kotak persetujuan dicentang.
4. **Simulasi (5 pesan):** baca pesan, pilih indikator, pilih tindakan, lalu KIRIM JAWABAN. Kalau memilih "Klik link", pengguna dibawa ke halaman login palsu dan harus memilih tindakan lagi.
5. **Umpan balik per pesan:** benar atau salah, poin, indikator yang benar, salah, dan terlewat, plus penjelasan.
6. **Hasil akhir:** kategori, jumlah keputusan tepat, total skor, dan tabel per pesan. Ada tombol untuk mengulang dari awal.

### C2. Aturan simulasi

- 5 pesan, urutan acak, campuran phishing dan pesan asli.
- Indikator ditampilkan sebagai pil satu warna supaya tidak memberi petunjuk. Warna merah dan hijau baru muncul di halaman umpan balik.
- Panel indikator dibuka dan ditutup dengan tombol panah. Saat dibuka, panel menimpa kotak pesan di atasnya. Indikator yang diklik pindah ke daftar "Indikator pilihanmu", dan ✕ mengembalikannya.
- Daftar `indicators` di setiap skenario berisi ciri yang **benar-benar ada** di pesan, termasuk ciri aman (hijau), bukan hanya ciri phishing.

### C3. Penilaian

**Poin keputusan (tindakan)**

| Tindakan di pesan | Pesan phishing | Pesan asli |
|---|---|---|
| Laporkan | 5 | 0 |
| Verifikasi lewat kanal resmi | 5 | 3 |
| Abaikan | 3 | 1 |
| Klik link | lanjut ke halaman login | 3 |

| Tindakan di halaman login | Phishing | Asli |
|---|---|---|
| Laporkan halaman | 5 | 0 |
| Periksa URL lalu tutup | 4 | 3 |
| Tutup halaman | 3 | 1 |
| Tekan Masuk | 0 | 3 |

Keputusan dianggap **BENAR** kalau poinnya minimal 3.

**Poin indikator:** jumlah bobot indikator yang dipilih dengan benar, dikurangi 1 untuk setiap indikator yang dipilih tapi tidak ada di pesan. Nilai terendahnya 0.

**Kategori akhir (dari 5 pesan):**

| Keputusan benar | Kategori |
|---|---|
| 4–5 | Waspada |
| 3 | Setengah waspada |
| 0–2 | Berisiko |

Catatan: "Verifikasi" selalu bernilai minimal 3, sehingga pemain bisa memilihnya terus dan tetap mendapat hasil Waspada. Ada usulan menurunkan nilainya untuk pesan asli menjadi 2 (belum diputuskan).

### C4. Privasi dan keamanan

- Nama hanya untuk tampilan dan tidak masuk log. Log hanya berisi ID sesi acak 6 karakter.
- Semua pesan dan domain adalah simulasi (`.example`). Kolom login palsu diisi dummy dan dikunci.
- Pengguna selalu diingatkan untuk tidak memasukkan data asli.

### C5. Aksesibilitas

- Kontras teks terang di atas latar gelap.
- Error tidak hanya ditandai warna, tetapi juga dengan ikon dan teks ("Nama tidak boleh kosong.").
- Tombol nonaktif disertai petunjuk ("Centang persetujuan dulu untuk melanjutkan").

---

## Bagian D. Status proyek

| Tahap | Status |
|---|---|
| Ide dan konsep | Selesai |
| Beranda (dengan K01) | Selesai |
| Halaman nama dan ID card | Selesai |
| Pop-up langkah kerja | Selesai |
| Animasi (file `animasi.py` dan di dalam `app.py`) | Selesai |
| Konten 5 skenario + indikator hijau | Draft, menunggu persetujuan |
| Halaman simulasi tema baru (pil indikator, panel panah) | Mockup selesai, kode belum |
| Halaman umpan balik dan hasil tema baru | Belum |
| Pengujian dengan 10 orang | Belum |
| Publikasi | Belum |

## Bagian E. Prompt siap tempel

> Lanjutkan proyek PhisX (Streamlit, tema cyber gelap). Latar `#0B1120` dengan garis kotak hijau tipis bergerak. Panel `#131C31`, border `#293548`, radius 20–24px. Hijau `#2EE59D` untuk aksen dan tombol (teks tombol `#0B1120`), biru neon `#38BDF8` untuk K01 dan ID sesi, merah `#F87171` untuk salah, kuning `#FBBF24` untuk peringatan. Judul besar Montserrat 900 dengan kilau hijau, teks biasa Plus Jakarta Sans, logo dan tombol Space Grotesk, label JetBrains Mono. Header PHISX – K01 – PHISHING DETECTIVE dan penanda langkah sama seperti `app.py`. Buatkan halaman: [isi di sini].
