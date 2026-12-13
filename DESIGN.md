# PhisX (Phishing Detective): Panduan Desain dan Teknis

Aplikasi web edukasi berbasis gamifikasi yang melatih pengguna mengenali link dan pesan phishing lewat kuis interaktif. Dokumen ini adalah acuan supaya halaman berikutnya konsisten dengan halaman utama.

## 1. Teknologi

| Bagian | Yang dipakai |
|---|---|
| Bahasa utama | Python, framework Streamlit (`layout="wide"`) |
| Tampilan | HTML lewat `st.markdown(..., unsafe_allow_html=True)`, CSS (`@keyframes`, `::before`/`::after`, `mask-image`, `:has()`), SVG buatan sendiri |
| Pindah halaman | `st.session_state.page` bernilai `"home"` atau `"quiz"`, dipanggil lewat `{"home": home, "quiz": quiz}[...]()` |
| Prototipe desain | Kanvas Claude (HTML, CSS, SVG) |
| File utama | `halaman_utama.py` |
| Cara menjalankan | `cd ~/Phishing-Detective`, aktifkan venv, lalu `streamlit run halaman_utama.py` |

## 2. Font (Google Fonts)

```css
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;800;900&family=Rajdhani:wght@500;600;700&display=swap');
```

| Font | Dipakai untuk | Ukuran, berat, jarak huruf |
|---|---|---|
| Orbitron | Logo PHISX | 22px, berat 900, spasi 0.08em |
| Orbitron | Judul besar | `clamp(24px, 3.4vw, 44px)`, berat 800, spasi 0.06em |
| Orbitron | Teks header kanan, label | 13px, berat 700, spasi 0.2em |
| Orbitron | Teks tombol | 20px, berat 800, spasi 0.2em |
| Rajdhani | Kalimat isi | 28px, berat 600, tinggi baris 1.35 |
| Rajdhani | Keterangan kecil | 19px, berat 500 |

Font pixel lama (Press Start 2P dan Pixelify Sans) sudah tidak dipakai. Jangan memakai font di luar Orbitron dan Rajdhani.

## 3. Warna

| Peran | Kode |
|---|---|
| Latar halaman | `#0B1424` |
| Header | `#0A1322` (di desain: `rgba(10,19,34,0.7)`) |
| Panel dan kartu | `rgba(20,35,58,0.85)` (basis `#14233A`; kartu dalam `#12223A`) |
| Border panel | `rgba(52,211,153,0.28)` |
| Border header | `rgba(52,211,153,0.2)` |
| Teks utama | `#E6F1FF` |
| Teks isi | `#D6E6F7` |
| Teks sekunder | `#9DB4D3` |
| Hijau utama (aksen) | `#34D399` |
| Hijau tua (sirip ikan) | `#10B981` |
| Bayangan tombol | `#0E8F63` |
| Hover tombol | `#4ADEA8` |
| Tombol ditekan | `#2FC48D` |
| Teks di atas tombol hijau | `#062B1D` |
| Kilau putih-hijau | `#F2FFF9` |
| Bahaya atau salah | `#FF4D6D` |
| Peringatan | `#FFD23F` |
| Info atau biru muda | `#4CC9F0` |
| Ungu | `#7C5CFF` |
| Garis tepi ilustrasi | `#0A1322`, `#0F1A2B` |

Aturan makna warna: hijau untuk benar, aman, dan aksi utama. Merah muda `#FF4D6D` untuk salah atau phishing. Kuning `#FFD23F` untuk peringatan.

## 4. Efek cahaya dan animasi

| Elemen | Efek | Durasi |
|---|---|---|
| Judul (`glowtitle`) | Kilau putih menyapu huruf dan glow berdenyut | 4 dtk dan 3 dtk |
| Logo (`neon`) | Glow neon dan berkedip pelan | 5 dtk |
| Latar | Garis kotak 56px hijau tipis (`rgba(52,211,153,0.13)`) bergerak ke samping, memudar di tepi | 6 dtk, linear |
| Panel gambar | Cahaya diagonal lewat | 5,5 dtk |
| Tombol START | Glow berdenyut dan kilau putih lewat | 2,4 dtk dan 2,8 dtk |
| Kail dan kartu | Goyang ±2° (`sway`) | 4 dtk, 4 dtk, 5 dtk |
| Ikan, `$`, `€` | Naik turun 8px (`bob`) | 3 dtk |
| Amplop | Naik turun (`float`) | 3,6 dtk |
| Segitiga dan badge ✕ | Berkedip (`blink`) | 1,6 dtk |
| Aura di belakang ikan | Membesar dan mengecil (`halo`) | 3 dtk |
| Kursor `_` di judul | Berkedip | 1 dtk |

## 5. Tata letak halaman utama

- Lebar kontainer maksimal 1100px, padding samping 3rem, rata tengah.
- Urutan dari atas: header (tinggi 72px, logo di kiri, "PHISHING DETECTIVE" di kanan, garis bawah tipis), judul di tengah, panel ilustrasi (maksimal 760px, radius 24px, bayangan hijau tipis), kalimat ajakan, tombol START (260 x 64px, radius 14px, rata tengah), keterangan kecil.

## 6. Aturan untuk halaman berikutnya

- Pakai header, latar kotak bergerak, dan font yang sama.
- Judul halaman memakai class `glowtitle`, logo memakai class `neon`.
- Tombol memakai gaya START yang sama. Tombol sekunder bisa berupa garis hijau tanpa isi.
- Kartu atau soal memakai panel `rgba(20,35,58,0.85)` dengan border hijau tipis dan radius 16 sampai 24px.
- Jawaban benar ditandai hijau `#34D399`, jawaban salah merah muda `#FF4D6D`.

## 7. Catatan teknis Streamlit

- Teks tombol ada di dalam elemen `<p>`, jadi style tombol harus menargetkan `.stButton > button *`.
- Menengahkan tombol memakai `[data-testid="stElementContainer"]:has(.stButton)` dan `st.columns([1,1,1])`.
- Blok HTML di `st.markdown` tidak boleh punya baris kosong atau indentasi 4 spasi, karena akan dibaca sebagai teks biasa.
- Animasi tidak jalan kalau "Animation effects" di Windows dimatikan.
- Nama file tanpa spasi (`halaman_utama.py`).

## 8. Status proyek

| Tahap | Status |
|---|---|
| Ide dan konsep | Selesai |
| Desain halaman utama | Selesai |
| Halaman soal | Belum |
| Halaman hasil dan skor | Belum |
| Konten soal, jawaban, penjelasan | Belum |
| Logika kuis (skor, pindah soal) | Belum |
| Pengujian | Belum |
| Publikasi | Belum |

## 9. Prompt siap tempel untuk percakapan berikutnya

> Lanjutkan proyek PhisX (Streamlit, tema cyber gelap). Pakai font Orbitron (judul, tombol, label) dan Rajdhani (isi). Latar `#0B1424` dengan kotak hijau tipis bergerak ke samping. Aksen hijau `#34D399` bercahaya, benar = hijau, salah = `#FF4D6D`, peringatan `#FFD23F`. Panel `rgba(20,35,58,0.85)` dengan border `rgba(52,211,153,0.28)` dan radius 24px. Tombol hijau `#34D399` dengan teks `#062B1D`, glow, dan kilau berjalan. Judul memakai kilau hijau menyapu. Header dan gaya sama dengan `halaman_utama.py`. Buatkan halaman: [isi di sini].
