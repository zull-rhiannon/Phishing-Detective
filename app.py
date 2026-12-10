import json
import random
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st

BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "scenarios.json"
LOG_FILE = BASE / "logs" / "results.log"

EMAIL_LABELS = {
    "abaikan": "Abaikan pesan",
    "laporkan": "Laporkan sebagai phishing",
    "verifikasi": "Verifikasi lewat kanal resmi",
    "klik_link": "Klik link",
}
LOGIN_LABELS = {
    "masuk": "Tekan tombol Masuk",
    "tutup": "Tutup halaman",
    "periksa_url": "Periksa URL dulu, lalu tutup",
    "laporkan": "Laporkan halaman ini",
}
# Kunci True = skenario phishing, False = skenario sah
EMAIL_POINTS = {
    True: {"abaikan": 3, "laporkan": 5, "verifikasi": 5, "klik_link": 0},
    False: {"abaikan": 1, "laporkan": 0, "verifikasi": 3, "klik_link": 3},
}
LOGIN_POINTS = {
    True: {"masuk": 0, "tutup": 3, "periksa_url": 4, "laporkan": 5},
    False: {"masuk": 3, "tutup": 1, "periksa_url": 3, "laporkan": 0},
}
BATAS_BENAR = 3  # poin keputusan minimal agar dianggap BENAR

# ---------- Gaya tampilan (hitam putih, bubble abu-abu) ----------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap');
:root{ --bg:#000000; --surface:#2E2E2E; --surface2:#3D3D3D; --line:#4F4F4F; --text:#FFFFFF; --muted:#D0D0D0; }
#MainMenu, footer, header[data-testid="stHeader"]{visibility:hidden;height:0;}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"]{background:var(--bg) !important;}
.block-container{max-width:920px;padding-top:2.5rem;padding-bottom:5rem;}
html, body, .stMarkdown, p, li, label, span{font-family:'Inter',system-ui,sans-serif;}

/* Hero */
.chip{display:inline-block;padding:6px 14px;border:1px solid var(--line);border-radius:999px;color:var(--muted);font-size:.82rem;margin-bottom:18px;}
.judul{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:clamp(2.6rem,7vw,4.2rem);line-height:1.02;letter-spacing:-.03em;margin:0 0 16px;color:#fff;}
.sub{font-size:1.1rem;color:var(--muted);max-width:34ch;line-height:1.6;margin-bottom:18px;}
.meta{font-size:.85rem;color:var(--muted);line-height:1.7;}
.tags{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px;}
.tags span{padding:5px 12px;border-radius:8px;border:1px solid var(--line);font-size:.82rem;color:#fff;}

/* Contoh pesan */
.phone{background:var(--surface);border:1px solid var(--line);border-radius:22px;padding:18px;}
.phone .who{font-size:.8rem;color:var(--muted);padding-bottom:12px;border-bottom:1px solid var(--line);margin-bottom:14px;}
.phone .who b{display:block;color:#fff;font-weight:500;}
.bubble-msg{background:var(--surface2);border-radius:4px 16px 16px 16px;padding:14px;font-size:.95rem;line-height:1.7;color:#fff;}
.flag{background:#fff;color:#000;border-radius:3px;padding:0 4px;}
.risk{display:flex;flex-wrap:wrap;gap:6px;margin-top:14px;}
.risk span{font-size:.76rem;padding:4px 10px;border-radius:999px;border:1px solid var(--line);color:var(--muted);}
.caption{margin-top:10px;font-size:.78rem;color:var(--muted);text-align:center;}

/* Bagian + bubble */
.sec{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:1.8rem;letter-spacing:-.02em;margin:64px 0 18px;color:#fff;}
.bubble{background:var(--surface);border:1px solid var(--line);border-radius:20px;padding:24px;height:100%;}
.bubble h4{font-family:'Space Grotesk',sans-serif;font-size:1.1rem;margin:0 0 10px;color:#fff !important;}
.bubble p{font-size:.93rem;color:#E6E6E6 !important;margin:0;line-height:1.7;}
.bubble .no{display:inline-flex;width:30px;height:30px;border-radius:50%;background:#fff;color:#000 !important;font-weight:700;font-size:.85rem;align-items:center;justify-content:center;margin-bottom:12px;}
.bubble.kecil{padding:20px;}
.bubble.kecil p{font-size:.88rem;line-height:1.55;}
.gap{height:16px;}

/* CTA + form */
.cta{margin-top:64px;padding:36px;border-radius:24px;background:var(--surface);border:1px solid #fff;}
.cta h2{font-family:'Space Grotesk',sans-serif;font-size:1.9rem;margin:0 0 8px;color:#fff;}
.cta p{color:var(--muted);margin:0;}
div[data-testid="stForm"]{border:0;padding:0;margin-top:14px;background:transparent;}
div[data-testid="stTextInput"] input{border-radius:12px;padding:.75rem 1rem;}
div[data-testid="stFormSubmitButton"] button, div[data-testid="stButton"] button{background:#fff;color:#000;border:0;border-radius:12px;font-weight:600;padding:.6rem 1.8rem;}
div[data-testid="stFormSubmitButton"] button:hover, div[data-testid="stButton"] button:hover{background:#D4D4D4;color:#000;}

/* Halaman simulasi */
.topbar{display:flex;justify-content:space-between;align-items:center;padding-bottom:16px;margin-bottom:24px;border-bottom:1px solid var(--line);}
.topbar b{font-family:'Space Grotesk',sans-serif;font-size:1.3rem;color:#fff;}
.topbar span{font-size:.85rem;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:4px 12px;}
[class*="st-key-kotak"]{background:var(--surface);border:1px solid var(--line);border-radius:20px;padding:20px;}
</style>
"""


def bubble(judul, isi, no=None, kecil=False):
    nomor = f'<div class="no">{no}</div>' if no else ""
    kelas = "bubble kecil" if kecil else "bubble"
    return f'<div class="{kelas}">{nomor}<h4>{judul}</h4><p>{isi}</p></div>'


def jarak():
    st.markdown('<div class="gap"></div>', unsafe_allow_html=True)


def top_bar():
    nama = st.session_state.get("nama", "")
    st.markdown(
        f'<div class="topbar"><b>Phishing Detective</b><span>{nama}</span></div>',
        unsafe_allow_html=True,
    )


# ---------- data, state, log ----------
def load_data():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        st.error("File skenario hilang atau rusak. Pastikan ada data/scenarios.json.")
        st.stop()


def init_state(n):
    if "step" not in st.session_state:
        st.session_state.step = "home"
        st.session_state.idx = 0
        st.session_state.sid = uuid.uuid4().hex[:6]  # ID acak, bukan nama
        st.session_state.order = random.sample(range(n), n)
        st.session_state.results = []
        st.session_state.cur = {}


def write_log(sc_id, titik, tindakan, skor, hasil):
    LOG_FILE.parent.mkdir(exist_ok=True)
    baru = not LOG_FILE.exists()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        if baru:
            f.write("waktu,id_sesi,id_skenario,titik,tindakan,skor,hasil\n")
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"{waktu},{st.session_state.sid},{sc_id},{titik},{tindakan},{skor},{hasil}\n")


# ---------- logika scoring ----------
def hitung_indikator(sc, catalog, dipilih):
    ada = set(sc["indicators"])
    dipilih = set(dipilih)
    benar = dipilih & ada
    salah = dipilih - ada          # salah curiga
    terlewat = ada - dipilih
    skor = sum(catalog[k]["bobot"] for k in benar) - len(salah)
    return benar, salah, terlewat, max(0, skor)


def selesai(sc, poin_keputusan, tindakan_akhir):
    cur = st.session_state.cur
    st.session_state.results.append({
        "id": sc["id"],
        "jenis": "phishing" if sc["is_phishing"] else "sah",
        "tindakan": tindakan_akhir,
        "poin_keputusan": poin_keputusan,
        "poin_indikator": cur["skor_ind"],
        "total": poin_keputusan + cur["skor_ind"],
        "benar": poin_keputusan >= BATAS_BENAR,
        "salah": cur["salah"],
        "terlewat": cur["terlewat"],
    })
    st.session_state.step = "feedback"
    st.rerun()


# ---------- halaman ----------
def page_home():
    kiri, kanan = st.columns([1.1, 1], gap="large")
    with kiri:
        st.markdown(
            '<div class="chip">Mini PBL &middot; Build Cybersecurity for Humans</div>'
            '<div class="judul">Phishing Detective</div>'
            '<div class="sub">Latih kemampuanmu mengenali pesan penipuan digital sebelum jadi korban sungguhan.</div>'
            '<div class="meta">Politeknik Negeri Batam<br>Rekayasa Keamanan Siber &middot; Kelas 1A</div>'
            '<div class="tags"><span>Email</span><span>WhatsApp</span><span>Web palsu</span></div>',
            unsafe_allow_html=True,
        )
    with kanan:
        st.markdown(
            '<div class="phone">'
            '<div class="who">Pesan masuk<b>layanan-akun@bank-aman.top</b></div>'
            '<div class="bubble-msg"><span class="flag">Akun Anda akan diblokir dalam 1 jam!</span> '
            'Segera verifikasi di <span class="flag">bit.ly/verifikasi-akun</span> '
            'dan kirim <span class="flag">kode OTP</span> Anda.</div>'
            '<div class="risk"><span>Domain janggal</span><span>Nada mendesak</span>'
            '<span>Tautan dipendekkan</span><span>Minta OTP</span></div></div>'
            '<div class="caption">Contoh fiktif untuk latihan</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="sec">Latar belakang</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.markdown(bubble("Apa itu phishing?",
        "Penipuan digital yang menyamar sebagai pihak tepercaya, seperti bank, kurir, atau instansi, "
        "untuk mencuri data pribadi, kata sandi, atau kode OTP lewat email, WhatsApp, SMS, dan situs palsu."), unsafe_allow_html=True)
    b.markdown(bubble("Masalahnya",
        "Banyak orang masih kurang waspada terhadap keamanan akun dan datanya. Pelaku membuat pesan yang "
        "meyakinkan dan menekan korban agar bertindak cepat tanpa berpikir."), unsafe_allow_html=True)
    c.markdown(bubble("Solusi kami",
        "Aplikasi latihan untuk menganalisis pesan secara aman, memakai data simulasi dan "
        "tanpa meminta data asli, lengkap dengan skor dan umpan balik."), unsafe_allow_html=True)

    st.markdown('<div class="sec">Kenapa kami memilih proyek ini</div>', unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    r1.markdown(bubble("Dekat dengan keseharian",
        "Phishing adalah ancaman yang paling sering ditemui, dan siapa pun bisa menjadi sasaran."), unsafe_allow_html=True)
    r2.markdown(bubble("Soal kebiasaan manusia",
        "Serangan ini bergantung pada kelalaian pengguna, jadi solusinya adalah edukasi dan pembiasaan, bukan hanya teknologi."), unsafe_allow_html=True)
    jarak()
    r3, r4 = st.columns(2)
    r3.markdown(bubble("Belajar lewat mencoba",
        "Format simulasi membuat pengguna langsung mendapat skor dan umpan balik dari setiap keputusannya."), unsafe_allow_html=True)
    r4.markdown(bubble("Memadukan tiga mata kuliah",
        "Proyek ini bisa diuji oleh minimal 10 pengguna di luar kelompok untuk melihat manfaatnya."), unsafe_allow_html=True)

    st.markdown('<div class="sec">Cara bermain</div>', unsafe_allow_html=True)
    s = st.columns(4)
    s[0].markdown(bubble("Baca pesan", "Pesan simulasi tampil dalam urutan acak.", no="1", kecil=True), unsafe_allow_html=True)
    s[1].markdown(bubble("Centang indikator", "Pilih ciri yang menurutmu mencurigakan.", no="2", kecil=True), unsafe_allow_html=True)
    s[2].markdown(bubble("Pilih tindakan", "Klik link, verifikasi, abaikan, atau laporkan.", no="3", kecil=True), unsafe_allow_html=True)
    s[3].markdown(bubble("Lihat hasil", "Skor, umpan balik, dan kategori risikomu.", no="4", kecil=True), unsafe_allow_html=True)

    st.markdown('<div class="sec">Bahasa dan teknologi</div>', unsafe_allow_html=True)
    t = st.columns(3)
    t[0].markdown(bubble("Python", "Logika program: pengacakan pesan, pengecekan tindakan, perhitungan skor, dan kategori."), unsafe_allow_html=True)
    t[1].markdown(bubble("Streamlit", "Kerangka web berbasis Python untuk membuat antarmuka interaktif dengan cepat."), unsafe_allow_html=True)
    t[2].markdown(bubble("Linux (WSL)", "Tempat aplikasi dijalankan, hasil disimpan ke file log, dan dicari dengan grep."), unsafe_allow_html=True)

    st.markdown('<div class="sec">Mata kuliah yang berkaitan</div>', unsafe_allow_html=True)
    m = st.columns(3)
    m[0].markdown(bubble("Dasar Keamanan Siber", "Jenis dan ciri phishing, risikonya, serta rekomendasi tindakan aman."), unsafe_allow_html=True)
    m[1].markdown(bubble("Algoritma dan Pemrograman", "Input pengguna, aturan penilaian, percabangan, perulangan, dan output skor."), unsafe_allow_html=True)
    m[2].markdown(bubble("Linux Fundamental", "Menjalankan aplikasi di Linux, menyimpan hasil ke file log, dan mencarinya dengan grep."), unsafe_allow_html=True)

    st.markdown(
        '<div class="cta"><h2>Siap menjadi detektif?</h2>'
        '<p>Masukkan namamu lalu mulai menilai pesan simulasi. Tidak ada data asli yang diminta.</p></div>',
        unsafe_allow_html=True,
    )
    with st.form("form_masuk"):
        nama = st.text_input("Nama", max_chars=40, placeholder="Nama kamu")
        masuk = st.form_submit_button("Masuk")

    if masuk:
        if not nama.strip():
            st.error("Nama tidak boleh kosong.")
        else:
            st.session_state["nama"] = nama.strip()  # hanya untuk tampilan, tidak masuk log
            st.session_state.step = "intro"
            st.rerun()


def page_intro():
    top_bar()
    st.markdown(
        bubble("Cara kerja",
               "Kamu akan melihat beberapa pesan simulasi. Tentukan mana yang mencurigakan "
               "dan apa yang akan kamu lakukan."),
        unsafe_allow_html=True,
    )
    jarak()
    st.markdown(
        bubble("Soal data",
               "Semua data di sini simulasi. Jangan memasukkan data asli apa pun. "
               "Jawabanmu dicatat tanpa nama (hanya ID acak) untuk keperluan tugas. "
               "Kamu boleh berhenti kapan saja."),
        unsafe_allow_html=True,
    )
    jarak()
    if st.button("Mulai"):
        st.session_state.step = "email"
        st.rerun()


def page_email(sc, catalog):
    top_bar()
    st.subheader(f"Pesan {st.session_state.idx + 1} dari {len(st.session_state.order)}")
    with st.container(border=True, key="kotak_pesan"):
        st.markdown(f"**Dari:** {sc['from']}")
        st.markdown(f"**Subjek:** {sc['subject']}")
        st.write(sc["body"])
        st.code(sc["link_text"], language=None)  # teks biasa, bukan link yang bisa diklik

    dipilih = st.multiselect(
        "Indikator mencurigakan yang kamu lihat (boleh kosong):",
        options=list(catalog.keys()),
        format_func=lambda k: catalog[k]["label"],
        key=f"ind_{sc['id']}",
    )
    aksi = st.radio(
        "Apa yang akan kamu lakukan?",
        options=list(EMAIL_LABELS.keys()),
        format_func=lambda k: EMAIL_LABELS[k],
        index=None,
        key=f"aksi_{sc['id']}",
    )
    if st.button("Kirim jawaban"):
        if aksi is None:
            st.warning("Pilih tindakanmu dulu sebelum mengirim.")
            return
        benar, salah, terlewat, skor_ind = hitung_indikator(sc, catalog, dipilih)
        poin = EMAIL_POINTS[sc["is_phishing"]][aksi]
        write_log(sc["id"], "email", aksi, poin, "BENAR" if poin >= BATAS_BENAR else "SALAH")
        st.session_state.cur = {
            "salah": sorted(salah),
            "terlewat": sorted(terlewat),
            "skor_ind": skor_ind,
        }
        if aksi == "klik_link":
            st.session_state.step = "login"
            st.rerun()
        else:
            selesai(sc, poin, aksi)


def page_login(sc):
    top_bar()
    st.warning("Kamu mengklik link di pesan tadi, dan halaman ini terbuka.")
    with st.container(border=True, key="kotak_login"):
        st.caption(f"Alamat: {sc['login_url']}")
        st.markdown(f"### {sc['login_title']}")
        if sc.get("login_banner"):
            st.error(sc["login_banner"])
        # Kolom diisi dummy dan dikunci: tidak ada data asli yang bisa diketik
        st.text_input("Username", value="user_dummy", disabled=True, key=f"u_{sc['id']}")
        st.text_input("Password", value="dummy1234", type="password", disabled=True,
                      key=f"p_{sc['id']}")
        st.caption("Simulasi: kolom diisi dummy dan dikunci. Jangan masukkan data asli.")

    aksi = st.radio(
        "Apa yang kamu lakukan di halaman ini?",
        options=list(LOGIN_LABELS.keys()),
        format_func=lambda k: LOGIN_LABELS[k],
        index=None,
        key=f"login_{sc['id']}",
    )
    if st.button("Kirim tindakan"):
        if aksi is None:
            st.warning("Pilih tindakanmu dulu.")
            return
        poin = LOGIN_POINTS[sc["is_phishing"]][aksi]
        write_log(sc["id"], "halaman_login", aksi, poin,
                  "BENAR" if poin >= BATAS_BENAR else "SALAH")
        selesai(sc, poin, aksi)


def page_feedback(sc, catalog):
    top_bar()
    r = st.session_state.results[-1]
    if r["benar"]:
        st.success("Keputusanmu tepat.")
    else:
        st.error("Keputusanmu berisiko atau kurang tepat untuk skenario ini.")
    st.write(
        f"Poin keputusan: {r['poin_keputusan']} | Poin indikator: {r['poin_indikator']} "
        f"| **Total: {r['total']}**"
    )
    if r["terlewat"]:
        st.markdown("**Indikator yang terlewat:**")
        for k in r["terlewat"]:
            st.write(f"- {catalog[k]['label']}")
    if r["salah"]:
        st.markdown("**Kamu curiga, tapi indikator ini tidak ada di pesan:**")
        for k in r["salah"]:
            st.write(f"- {catalog[k]['label']}")
    st.info(sc["penjelasan"])
    if st.button("Lanjut"):
        st.session_state.idx += 1
        habis = st.session_state.idx >= len(st.session_state.order)
        st.session_state.step = "end" if habis else "email"
        st.rerun()


def page_end():
    top_bar()
    hasil = st.session_state.results
    n_benar = sum(r["benar"] for r in hasil)
    persen = round(100 * n_benar / len(hasil))
    total = sum(r["total"] for r in hasil)
    if persen >= 80:
        kategori = "Waspada"
    elif persen >= 50:
        kategori = "Setengah waspada"
    else:
        kategori = "Berisiko"
    st.subheader(f"Hasil akhir: {kategori}")
    st.write(f"Keputusan tepat: {n_benar} dari {len(hasil)} ({persen}%) | Total skor: {total}")
    st.table([
        {"Skenario": r["id"], "Jenis": r["jenis"], "Tindakan": r["tindakan"],
         "Total": r["total"], "Hasil": "Benar" if r["benar"] else "Salah"}
        for r in hasil
    ])
    if st.button("Ulangi dari awal"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()


# ---------- program utama ----------
def main():
    st.set_page_config(page_title="Phishing Detective", page_icon="🕵️")
    st.markdown(CSS, unsafe_allow_html=True)
    data = load_data()
    catalog = data["indikator"]
    skenario = data["skenario"]
    init_state(len(skenario))

    step = st.session_state.step
    if step == "home":
        page_home()
    elif step == "intro":
        page_intro()
    elif step == "end":
        page_end()
    else:
        sc = skenario[st.session_state.order[st.session_state.idx]]
        if step == "email":
            page_email(sc, catalog)
        elif step == "login":
            page_login(sc)
        elif step == "feedback":
            page_feedback(sc, catalog)


main()
