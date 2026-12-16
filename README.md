# Phishing Detective

Aplikasi simulasi untuk melatih kewaspadaan terhadap phishing.
Mini PBL RKS101 Algoritma dan Pemrograman, terintegrasi dengan Dasar Keamanan Siber dan Linux Fundamental.
Kelas 1A Reguler Pagi, Kelompok K01 (PhisX).

> Semua pesan, tautan, dan halaman login di aplikasi ini adalah **simulasi**. Jangan memasukkan data asli apa pun.

## Fitur utama
- Pesan simulasi (email) dibaca dari berkas `data/scenarios.json`, ditampilkan secara acak.
- Pengguna memilih **indikator** yang dicurigai dan satu **tindakan** (abaikan, laporkan, verifikasi lewat kanal resmi, atau klik link).
- Bila memilih "Klik link", muncul halaman login simulasi (kolom dummy dan terkunci), lalu pengguna memilih tindakan lanjutan.
- Skor dihitung dari poin tindakan dan skor indikator, lalu feedback menampilkan hasil, indikator terlewat atau salah curiga, dan penjelasan.
- Hasil akhir berupa kategori: Waspada, Setengah Waspada, atau Berisiko.
- Setiap keputusan dicatat ke log **anonim** (ID sesi acak, tanpa nama).

## Cara menjalankan (WSL/Linux)
```bash
git clone https://github.com/zull-rhiannon/Phishing-Detective.git
cd Phishing-Detective
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Buka alamat yang muncul di terminal (biasanya `http://localhost:8501`).

Catatan:
- Folder `venv/` tidak ikut repo, jadi setiap laptop membuat venv sendiri.
- Folder `logs/` dibuat otomatis saat jawaban pertama dikirim.
- Di Ubuntu, bila pembuatan venv gagal, jalankan `sudo apt install python3-venv`.

## Struktur folder
```
Phishing-Detective/
├── app.py              # program utama (Streamlit)
├── data/
│   └── scenarios.json  # skenario dan indikator beserta bobotnya
├── requirements.txt    # daftar paket Python
├── .streamlit/         # pengaturan tampilan
├── logs/               # log hasil interaksi (tidak ikut repo)
└── README.md
```

## Penilaian singkat
- **Skor indikator**: jumlah bobot indikator yang dipilih dengan benar dikurangi jumlah indikator salah curiga (minimal 0).
- **Poin keputusan**: dari tabel poin tindakan (berbeda untuk skenario phishing dan sah).
- **Hasil skenario**: BENAR bila poin keputusan >= 3, selain itu SALAH.
- **Kategori akhir**: persentase skenario BENAR. 80 atau lebih = Waspada, 50 sampai kurang dari 80 = Setengah Waspada, kurang dari 50 = Berisiko.

(Ubah angka di atas bila bobot atau ambang berubah.)

## Bagian Linux
Log hasil interaksi disimpan di `logs/hasil.csv` (satu baris per keputusan: waktu, id_sesi, id_skenario, titik, tindakan, skor, hasil) dan dianalisis dengan perintah Linux, misalnya:
```bash
wc -l logs/hasil.csv                 # jumlah keputusan yang tercatat
grep ",SALAH," logs/hasil.csv        # keputusan yang salah
chmod 640 logs/hasil.csv             # batasi akses baca
sha256sum logs/hasil.csv             # bukti isi log tidak berubah
```

## Pembagian kerja
| Anggota | Peran | File / fungsi |
|---|---|---|
| Umar Zulfikar | Integrasi Linux (WSL), pembuat repo, dasar aplikasi web | `app.py` (`main()`, `write_log()`), `requirements.txt`, `.gitignore`, struktur repo |
| [Nama anggota 2] | [peran] | [file / fungsi] |
| [Nama anggota 3] | [peran] | [file / fungsi] |
| [Nama anggota 4] | [peran] | [file / fungsi] |

(Samakan dengan logbook masing-masing anggota.)

## Demo
Aplikasi di Streamlit Community Cloud: https://phishing-detective-rks.streamlit.app/
Catatan: disk di cloud bersifat sementara, jadi log hanya dikumpulkan dan dianalisis dari versi lokal di WSL.

## Status dan rencana
- Sprint 1: alur inti berjalan (skenario, keputusan, indikator, skor, feedback, log anonim).
- Sprint 2: [tambah skenario dan indikator, user testing, analisis log, perbaikan].

## Catatan
- Data pengguna hanya berupa ID sesi acak. Jangan memasukkan nama asli ke log atau repo.
- AI generatif (Claude) digunakan untuk ide, penjelasan, dan membantu menyusun draf kode dan dokumen. Semua anggota dapat menjelaskan alur kodenya.
