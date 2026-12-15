
import html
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

# ---------- Gaya tampilan halaman intro, simulasi, umpan balik, hasil (hitam putih, bubble abu-abu) ----------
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


# =====================================================================
# TAMPILAN BARU: BERANDA DAN HALAMAN NAMA (dari gabungan_utama_nama.py)
# TEMA (font, warna, latar, header, tombol, ID card) - tanpa gerakan
# =====================================================================
CSS_TEMA = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Montserrat:wght@800;900&display=swap');

#MainMenu, footer, header, [data-testid="stHeader"], [data-testid="stToolbar"] {display: none !important;}
.stApp {
    background-color: #0B1120;
    background-image: radial-gradient(ellipse at 50% 0%, rgba(46,229,157,0.12), transparent 60%);
    font-family: 'Plus Jakarta Sans', sans-serif;
}
/* garis kotak di latar (gerakannya di animasi.py) */
.stApp::before {content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none; background-image:linear-gradient(rgba(46,229,157,.10) 1px,transparent 1px),linear-gradient(90deg,rgba(46,229,157,.10) 1px,transparent 1px);background-size:56px 56px;-webkit-mask-image:radial-gradient(ellipse at 50% 40%,#000 25%,transparent 78%);mask-image:radial-gradient(ellipse at 50% 40%,#000 25%,transparent 78%);}
[data-testid="stAppViewContainer"] {position: relative; z-index: 1; background: transparent;}
[data-testid="stMain"] {overflow-x: hidden;}
.block-container {max-width: 1100px; padding: 0 3rem 3rem 3rem !important;}

/* header */
.phisx-header {position: relative; display: flex; justify-content: space-between; align-items: center; padding: 22px 0; margin-bottom: 36px; border-bottom: 1px solid #293548;}
.phisx-header .logo {font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 24px; letter-spacing: .04em; color: #2EE59D;}
.phisx-header .sub {font-family: 'JetBrains Mono', monospace; font-weight: 500; font-size: 12px; letter-spacing: .08em; color: #94A3B8;}
/* label kelompok di tengah header: biru neon (electric blue) #38BDF8 */
.phisx-header .kode {
    position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%);
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 22px; letter-spacing: .16em; padding-left: .16em; color: #38BDF8;
    text-shadow: 0 0 6px rgba(56,189,248,.95), 0 0 16px rgba(56,189,248,.7), 0 0 34px rgba(56,189,248,.45);
}
.neon {text-shadow: 0 0 10px rgba(46,229,157,.8), 0 0 24px rgba(46,229,157,.4);}

/* judul dan teks */
.phisx-title {font-size: clamp(28px, 3vw, 40px); text-align: center; margin-bottom: 14px;}
.phisx-title.home {margin-bottom: 32px;}
/* judul besar: font kotak tebal (Montserrat Black); teks biasa tetap Plus Jakarta Sans */
.glowtitle {
    font-family: 'Montserrat', sans-serif; font-weight: 900; letter-spacing: .01em; line-height: 1.2;
    background-image: linear-gradient(100deg, #2EE59D 0%, #2EE59D 32%, #F8FAFC 50%, #2EE59D 68%, #2EE59D 100%);
    background-size: 300% 100%; -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; color: transparent;
}
.phisx-text {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 18px; line-height: 1.5; color: #CBD5E1; text-align: center; max-width: 560px; margin: 28px auto 28px auto;}
.sub2 {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 18px; line-height: 1.5; color: #CBD5E1; text-align: center; max-width: 560px; margin: 0 auto 36px auto;}
.phisx-note {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 400; font-size: 13px; color: #94A3B8; text-align: center; margin-top: 18px;}
.hl {color: #2EE59D; text-shadow: 0 0 14px rgba(46,229,157,.55);}

/* tombol utama */
[data-testid="stElementContainer"]:has(.stButton) {width: 100% !important; display: flex; justify-content: center;}
.stButton {display: flex; justify-content: center;}
.stButton > button {
    min-width: 260px; min-height: 60px; padding: 0 44px; background: #2EE59D; border: none; border-radius: 14px;
    position: relative; overflow: hidden; transition: background .2s;
}
.stButton > button * {font-family: 'Space Grotesk', sans-serif !important; font-weight: 700 !important; font-size: 18px !important; letter-spacing: .1em; color: #0B1120 !important; margin: 0;}
.stButton > button:hover, .stButton > button:focus:not(:active) {background: #10B981; border: none; color: #0B1120;}
.stButton > button:active {transform: translateY(3px); background: #0EA371;}
.stButton > button::after {
    content: ""; position: absolute; top: 0; left: -60%; width: 36%; height: 100%; pointer-events: none;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.6), transparent); transform: skewX(-20deg);
}
/* tombol sekunder "← Kembali": teks saja */
.st-key-btn_kembali .stButton > button {background: none; box-shadow: none; animation: none; min-width: 0; min-height: 44px; padding: 0 12px; overflow: visible;}
.st-key-btn_kembali .stButton > button::after {display: none;}
.st-key-btn_kembali .stButton > button * {font-family: 'Plus Jakarta Sans', sans-serif !important; font-weight: 600 !important; font-size: 15px !important; letter-spacing: 0 !important; color: #94A3B8 !important;}
.st-key-btn_kembali .stButton > button:hover * {color: #38BDF8 !important;}

/* penanda langkah (monospace) */
.steps {display: flex; justify-content: center; flex-wrap: wrap; align-items: center; gap: 12px; margin-bottom: 28px;}
.steps .stp {display: flex; align-items: center; gap: 10px; font-family: 'JetBrains Mono', monospace; font-weight: 500; font-size: 12px; letter-spacing: .08em; color: #94A3B8;}
.steps .stp.on {color: #38BDF8;}
.steps .stp.done {color: #34D399;}
.steps .ln {width: 28px; height: 1px; background: #293548;}
.dot {width: 9px; height: 9px; border-radius: 50%; background: #38BDF8; box-shadow: 0 0 10px 2px rgba(56,189,248,.7);}
.dot.kuning {background: #FBBF24; box-shadow: 0 0 10px 2px rgba(251,191,36,.6);}
.dot.hijau {background: #34D399; box-shadow: 0 0 10px 2px rgba(52,211,153,.7);}

/* ID card agen (dipakai di halaman nama dan simulasi) */
.hang {display: flex; flex-direction: column; align-items: center; transform-origin: 50% 0;}
.idcard {
    position: relative; overflow: hidden; width: 100%; max-width: 260px; box-sizing: border-box; padding: 22px 20px;
    display: flex; flex-direction: column; align-items: center; gap: 14px;
    background: #131C31; border: 1.5px solid #F8FAFC; border-radius: 20px;
    box-shadow: 0 0 8px rgba(248,250,252,.55), 0 0 26px rgba(248,250,252,.22); transition: box-shadow .25s;
}
.idcard:hover {box-shadow: 0 0 12px rgba(248,250,252,.8), 0 0 38px rgba(248,250,252,.32);}
.idtitle {font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 12px; letter-spacing: .14em; color: #38BDF8;}
.avatar {width: 104px; height: 104px; border-radius: 50%; border: 2px solid #2EE59D; background: #0B1120; box-shadow: 0 0 28px rgba(46,229,157,.3); display: flex; align-items: center; justify-content: center;}
.idname {font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 20px; letter-spacing: .04em; color: #F8FAFC; text-align: center; overflow-wrap: anywhere;}
.idstat {display: flex; align-items: center; gap: 8px; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 14px; font-weight: 600; color: #FBBF24;}
.idstat.ok {color: #34D399;}
.idrow {width: 100%; display: flex; align-items: center; justify-content: space-between; padding-top: 12px; border-top: 1px solid #293548;}
.idrow .l {font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 500; letter-spacing: .08em; color: #94A3B8;}
.idrow .v {font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 700; letter-spacing: .2em; color: #38BDF8;}
.idrow .v.kosong {color: #94A3B8; letter-spacing: 0;}
.barcode {width: 100%; height: 26px; opacity: .6; background-image: repeating-linear-gradient(90deg, #CBD5E1 0 2px, transparent 2px 5px, #CBD5E1 5px 8px, transparent 8px 10px);}
</style>
"""


# =====================================================================
# ANIMASI (gerakan yang selalu jalan + getar kolom nama; tanpa animasi perpindahan halaman)
# =====================================================================
CSS_ANIMASI = """
<style>
/* latar kotak-kotak bergerak ke samping */
@keyframes gridmove {from {background-position: 0 0, 0 0} to {background-position: 56px 0, 56px 0}}
.stApp::before {animation: gridmove 6s linear infinite;}

/* K01 di header berdenyut biru */
@keyframes kodeglow {
    0%,100% {text-shadow: 0 0 6px rgba(56,189,248,.95), 0 0 16px rgba(56,189,248,.7), 0 0 34px rgba(56,189,248,.45);}
    50% {text-shadow: 0 0 8px rgba(56,189,248,1), 0 0 24px rgba(56,189,248,.9), 0 0 48px rgba(56,189,248,.6);}
}
.phisx-header .kode {animation: kodeglow 3s ease-in-out infinite;}

/* logo PHISX berkedip pelan */
@keyframes flicker {0%,18%,22%,25%,53%,57%,100% {opacity: 1} 20%,24%,55% {opacity: .55}}
.neon {animation: flicker 5s linear infinite;}

/* judul: kilau menyapu huruf + glow berdenyut */
@keyframes textshine {0% {background-position: 0% 0} 60%,100% {background-position: 100% 0}}
@keyframes titleglow {0%,100% {filter: drop-shadow(0 0 8px rgba(46,229,157,.35))} 50% {filter: drop-shadow(0 0 20px rgba(46,229,157,.7))}}
.glowtitle {animation: textshine 4s ease-in-out infinite, titleglow 3s ease-in-out infinite;}
@keyframes cur {50% {opacity: 0}}
.cursor {animation: cur 1s steps(1) infinite;}

/* tombol hijau: glow berdenyut + kilau putih lewat */
@keyframes btnglow {0%,100% {box-shadow: 0 0 16px rgba(46,229,157,.25), 0 5px 0 #0B7A55} 50% {box-shadow: 0 0 36px rgba(46,229,157,.55), 0 5px 0 #0B7A55}}
@keyframes shine {0% {left: -60%} 55%,100% {left: 130%}}
.stButton > button {animation: btnglow 2.4s ease-in-out infinite;}
.stButton > button::after {animation: shine 2.8s ease-in-out infinite;}
.st-key-btn_kembali .stButton > button {animation: none;}

/* titik penanda berkedip */
@keyframes blink {0%,100% {opacity: 1} 50% {opacity: .35}}
.dot, .blink {animation: blink 1.6s ease-in-out infinite;}

/* ilustrasi beranda: kail bergoyang, ikan naik turun, aura, cahaya lewat panel */
@keyframes sway {0%,100% {transform: rotate(-2deg)} 50% {transform: rotate(2deg)}}
.sway {animation: sway 4s ease-in-out infinite;}
.s1 {transform-origin: 70px 0px;}
.s2 {transform-origin: 205px 0px; animation-delay: -1.3s;}
.s3 {transform-origin: 480px 0px; animation-delay: -2.6s; animation-duration: 5s;}
@keyframes bob {0%,100% {transform: translateY(0)} 50% {transform: translateY(-8px)}}
.bob {animation: bob 3s ease-in-out infinite;}
.float {animation: bob 3.6s ease-in-out infinite; animation-delay: -1s;}
.fishglow {filter: drop-shadow(0 0 10px rgba(46,229,157,.8));}
@keyframes halo {0%,100% {opacity: .55; transform: scale(.94)} 50% {opacity: 1; transform: scale(1.06)}}
.halo {transform-box: fill-box; transform-origin: center; animation: halo 3s ease-in-out infinite;}
@keyframes sweep {0% {left: -40%} 60%,100% {left: 130%}}
.phisx-panel::after {content: ""; position: absolute; top: 0; left: -40%; width: 28%; height: 100%; pointer-events: none; background: linear-gradient(100deg, transparent, rgba(248,250,252,.08), transparent); transform: skewX(-18deg); animation: sweep 5.5s ease-in-out infinite;}
</style>
"""


def getar_kolom_nama():
    """Getar kolom nama setiap kali MASUK ditekan dengan nama kosong."""
    e = st.session_state.err_n
    st.markdown(
        f"""<style>
@keyframes getar{e} {{0%,100% {{transform: translateX(0)}} 15%,55% {{transform: translateX(-9px)}} 35%,75% {{transform: translateX(9px)}} 90% {{transform: translateX(-3px)}}}}
[class*="st-key-kartu_nama"] [data-testid="stTextInput"] div[data-baseweb="input"],
[class*="st-key-kartu_nama"] [data-testid="stTextInputRootElement"] {{
    border-color: #F87171 !important; box-shadow: 0 0 0 3px rgba(248,113,113,.22), 0 0 24px rgba(248,113,113,.3) !important;
    animation: getar{e} .45s ease-in-out both;
}}
</style>""",
        unsafe_allow_html=True,
    )


def pindah_halaman(tujuan):
    """Ganti halaman (tanpa animasi perpindahan). Memakai st.session_state.step milik app.py."""
    st.session_state.step = tujuan
    st.session_state.nav += 1


# =====================================================================
# KOMPONEN (ikon, header, penanda langkah, ID card)
# =====================================================================
HOOK = (
    '<svg aria-hidden="true" width="28" height="56" viewBox="0 0 28 56" style="display:block">'
    '<path d="M14 0V36" stroke="#F8FAFC" stroke-width="2.5" fill="none"/>'
    '<circle cx="14" cy="45" r="8" fill="none" stroke="#F8FAFC" stroke-width="2.5"/></svg>'
)
AVATAR = (
    '<svg role="img" aria-label="Siluet detektif dengan kaca pembesar" width="64" height="64" viewBox="0 0 64 64">'
    '<circle cx="30" cy="22" r="11" fill="#CBD5E1"/><path d="M8 58q0 -22 22 -22t22 22z" fill="#CBD5E1"/>'
    '<circle cx="48" cy="20" r="8" fill="none" stroke="#38BDF8" stroke-width="3"/>'
    '<path d="M54 26l7 7" stroke="#38BDF8" stroke-width="3" stroke-linecap="round"/></svg>'
)
LOCK = (
    '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/>'
    '<path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>'
)
ALERT = (
    '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#F87171" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>'
    '<path d="M12 7v6M12 16.5v.5"/></svg>'
)


def header(dengan_kode=True):
    """Header PHISX. dengan_kode=True menampilkan K01 di tengah."""
    kode = '<span class="kode">K01</span>' if dengan_kode else ""
    st.markdown(
        f'<div class="phisx-header"><span class="logo neon">PHISX</span>{kode}'
        '<span class="sub">PHISHING DETECTIVE</span></div>',
        unsafe_allow_html=True,
    )


def langkah_ke(aktif):
    """Penanda langkah: sebelum `aktif` dicentang hijau, `aktif` menyala biru (0 = NAMA)."""
    nama = ["01 NAMA", "02 LANGKAH KERJA", "03 SIMULASI", "04 HASIL"]
    isi = []
    for i, t in enumerate(nama):
        if i < aktif:
            isi.append(f'<span class="stp done">✓ {t}</span>')
        elif i == aktif:
            isi.append(f'<span class="stp on"><span class="dot"></span>{t}</span>')
        else:
            isi.append(f'<span class="stp">{t}</span>')
    return '<nav class="steps" aria-label="Langkah permainan">' + '<span class="ln"></span>'.join(isi) + '</nav>'


def kartu_id(nama, sid):
    """ID card di halaman nama: ID sesi disensor (-) sampai nama dimasukkan."""
    nama_tampil = html.escape(nama.upper()) if nama else "AGEN BARU"
    if sid:
        status = '<span class="idstat ok"><span class="dot hijau"></span>Terdaftar</span>'
        id_html = f'<span class="v">{html.escape(sid.upper())}</span>'
    else:
        status = '<span class="idstat"><span class="dot kuning"></span>Menunggu nama</span>'
        id_html = '<span class="v kosong">-</span>'
    return (
        f'<div class="hang">{HOOK}<div class="idcard">'
        f'<span class="idtitle">PHISX AGENT</span><div class="avatar">{AVATAR}</div>'
        f'<span class="idname">{nama_tampil}</span>{status}'
        f'<div class="idrow"><span class="l">ID SESI</span>{id_html}</div></div></div>'
    )


# =====================================================================
# HALAMAN UTAMA
# =====================================================================
# CSS khusus halaman ini (dipasang oleh main() hanya di beranda dan halaman nama)
CSS_UTAMA = """
<style>
/* panel ilustrasi */
.phisx-panel {
    position: relative; overflow: hidden; max-width: 760px; margin: 0 auto;
    background: #131C31; border: 1.5px solid #F8FAFC; border-radius: 24px;
    box-shadow: 0 0 8px rgba(248,250,252,.55), 0 0 26px rgba(248,250,252,.22), inset 0 0 14px rgba(248,250,252,.06);
    transition: box-shadow .25s;
}
.phisx-panel:hover {box-shadow: 0 0 12px rgba(248,250,252,.8), 0 0 38px rgba(248,250,252,.32), inset 0 0 18px rgba(248,250,252,.08);}
.phisx-panel .body {padding: 12px 20px; display: flex; justify-content: center;}
.phisx-panel svg {width: 100%; height: auto;}
</style>
"""

ILLUSTRATION = """
<svg role="img" aria-label="Ilustrasi umpan phishing" viewBox="0 0 560 220">
<defs><radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#2EE59D" stop-opacity=".65"/><stop offset="100%" stop-color="#2EE59D" stop-opacity="0"/></radialGradient></defs>
<ellipse class="halo" cx="340" cy="64" rx="112" ry="56" fill="url(#halo)"/>
<g class="sway s1">
<g stroke="#F8FAFC" stroke-width="2.5" fill="none"><path d="M70 0V88"/><path d="M70 88q0 14 -11 12"/></g>
<g transform="rotate(-25 70 130)"><rect x="15" y="108" width="110" height="44" rx="8" fill="#7C5CFF" stroke="#0B1120" stroke-width="2.5"/>
<text x="70" y="138" text-anchor="middle" font-family="monospace" font-size="24" font-weight="700" fill="#F8FAFC">* * * *</text></g>
</g>
<g class="sway s2">
<g stroke="#F8FAFC" stroke-width="2.5" fill="none"><path d="M205 0V62"/><path d="M205 62q0 14 -11 12"/></g>
<rect x="150" y="74" width="110" height="78" rx="8" fill="#F8FAFC" stroke="#0B1120" stroke-width="2.5"/>
<circle cx="180" cy="102" r="11" fill="#F87171"/><path d="M164 134q16 -22 32 0z" fill="#F87171"/>
<rect x="206" y="94" width="42" height="6" rx="3" fill="#0B1120"/><rect x="206" y="108" width="42" height="6" rx="3" fill="#7C5CFF"/><rect x="206" y="122" width="30" height="6" rx="3" fill="#7C5CFF"/>
</g>
<g class="sway s3">
<g stroke="#F8FAFC" stroke-width="2.5" fill="none"><path d="M480 0V84"/><path d="M480 84q0 14 -11 12"/></g>
<g transform="rotate(12 480 130)"><rect x="425" y="96" width="110" height="68" rx="8" fill="#38BDF8" stroke="#0B1120" stroke-width="2.5"/>
<rect x="425" y="112" width="110" height="14" fill="#0B1120"/><rect x="438" y="140" width="40" height="8" rx="3" fill="#0B1120"/><rect x="496" y="136" width="24" height="16" rx="3" fill="#FBBF24"/></g>
</g>
<g class="bob fishglow">
<polygon points="392,60 424,38 424,82" fill="#10B981" stroke="#0B1120" stroke-width="2.5" stroke-linejoin="round"/>
<ellipse cx="340" cy="60" rx="54" ry="25" fill="#2EE59D" stroke="#0B1120" stroke-width="2.5"/>
<path d="M330 36q10 -14 26 -12 -2 10 -8 14z" fill="#10B981" stroke="#0B1120" stroke-width="2.5" stroke-linejoin="round"/>
<circle cx="306" cy="54" r="4.5" fill="#0B1120"/><path d="M296 70q8 6 14 0" stroke="#0B1120" stroke-width="2.5" fill="none"/>
</g>
<g class="float">
<rect x="302" y="128" width="92" height="62" rx="8" fill="#F8FAFC" stroke="#0B1120" stroke-width="2.5"/>
<path d="M302 134l46 32 46 -32" stroke="#0B1120" stroke-width="2.5" fill="none"/>
<circle cx="378" cy="180" r="14" fill="#F87171" stroke="#0B1120" stroke-width="2.5"/>
<text x="378" y="186" text-anchor="middle" font-family="monospace" font-size="17" font-weight="700" fill="#0B1120">@</text>
</g>
<g class="blink">
<polygon points="232,170 256,210 208,210" fill="#FBBF24" stroke="#0B1120" stroke-width="2.5" stroke-linejoin="round"/>
<rect x="230" y="181" width="4" height="14" rx="2" fill="#0B1120"/><circle cx="232" cy="202" r="2.5" fill="#0B1120"/>
</g>
<g class="float"><text x="150" y="52" font-family="monospace" font-size="30" font-weight="700" fill="#38BDF8">$</text></g>
<g class="bob"><text x="505" y="66" font-family="monospace" font-size="30" font-weight="700" fill="#38BDF8">€</text></g>
<g class="bob"><ellipse cx="258" cy="26" rx="14" ry="5.5" fill="#38BDF8"/><polygon points="271,26 282,20 282,32" fill="#7C5CFF"/><circle cx="249" cy="25" r="1.5" fill="#0B1120"/></g>
<g class="blink"><circle cx="120" cy="190" r="12" fill="#F87171" stroke="#0B1120" stroke-width="2.5"/><path d="M114 184l12 12M126 184l-12 12" stroke="#0B1120" stroke-width="3" stroke-linecap="round"/></g>
<circle cx="40" cy="195" r="6" fill="none" stroke="#FBBF24" stroke-width="2"/><circle cx="455" cy="200" r="5" fill="none" stroke="#FBBF24" stroke-width="2"/>
</svg>
"""


def halaman_utama():
    header(dengan_kode=True)
    st.markdown(
        '<div class="phisx-title glowtitle home">SELAMAT DATANG DI PHISX!<span class="cursor">_</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="phisx-panel"><div class="body">{ILLUSTRATION}</div></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="phisx-text">Yuk, uji seberapa tajam instingmu saat menemukan '
        '<span class="hl">sebuah link!</span></div>',
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        if st.button("START", key="btn_start"):
            pindah_halaman("nama")
            st.rerun()
    st.markdown('<div class="phisx-note">Soal singkat, hasil langsung</div>', unsafe_allow_html=True)


# =====================================================================
# HALAMAN NAMA
# =====================================================================
# CSS khusus halaman ini (dipasang oleh main() hanya di beranda dan halaman nama)
CSS_NAMA = """
<style>
/* kartu form */
[class*="st-key-kartu_nama"] {
    position: relative; overflow: hidden; box-sizing: border-box; padding: 36px;
    background: #131C31; border: 1px solid #293548; border-radius: 24px;
    box-shadow: 0 0 48px rgba(46,229,157,.08); transition: border-color .25s, box-shadow .25s;
}
[class*="st-key-kartu_nama"]:hover {border-color: rgba(46,229,157,.4); box-shadow: 0 0 48px rgba(46,229,157,.18);}
.lbl {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 600; font-size: 13px; letter-spacing: .08em; color: #94A3B8;}
.help {display: flex; align-items: flex-start; gap: 10px; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 400; font-size: 15px; line-height: 1.6; color: #CBD5E1;}
.help svg {flex: none; margin-top: 3px;}
.errmsg {min-height: 22px; display: flex; align-items: center; gap: 8px; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 600; font-size: 15px; color: #F87171;}
.errmsg.sembunyi {visibility: hidden;}
.oktxt {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 18px; line-height: 1.5; color: #CBD5E1;}

/* kolom nama: div[data-baseweb="input"] = Streamlit lama, stTextInputRootElement = Streamlit baru */
[data-testid="stTextInput"] div[data-baseweb="input"], [data-testid="stTextInputRootElement"] {
    background: #1E293B; border: 1.5px solid #F8FAFC; border-radius: 12px; min-height: 56px; transition: border-color .2s, box-shadow .2s;
    box-shadow: 0 0 6px rgba(248,250,252,.5), 0 0 18px rgba(248,250,252,.18);
}
[data-testid="stTextInput"] div[data-baseweb="base-input"] {background: transparent;}
[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within, [data-testid="stTextInputRootElement"]:focus-within {border-color: #FFFFFF; box-shadow: 0 0 0 3px rgba(248,250,252,.22), 0 0 12px rgba(248,250,252,.7), 0 0 30px rgba(248,250,252,.3);}
[data-testid="stTextInput"] input {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 16px; color: #F8FAFC; padding: 0 18px;}
[data-testid="stTextInput"] input::placeholder {color: #94A3B8;}
[data-testid="InputInstructions"] {color: #94A3B8; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 12px;}

.st-key-btn_masuk, .st-key-btn_masuk .stButton, .st-key-btn_masuk button {width: 100%;}
</style>
"""


def halaman_nama():
    ss = st.session_state
    header(dengan_kode=False)
    st.markdown(langkah_ke(0), unsafe_allow_html=True)
    st.markdown(
        '<div class="phisx-title glowtitle">AYO DAFTARKAN DIRI JADI DETEKTIF<span class="cursor">_</span></div>'
        '<div class="sub2">Masukkan namamu lalu mulai menilai pesan simulasi. '
        '<span class="hl">Tidak ada data asli yang diminta.</span></div>',
        unsafe_allow_html=True,
    )

    kiri, kanan = st.columns([1, 1.25], gap="large", vertical_alignment="center")
    with kiri:
        # ID sesi = ss.sid dari init_state, ID yang sama yang ditulis ke log; disensor sampai nama valid
        st.markdown(kartu_id(ss.nama if ss.nama_ok else "", ss.sid if ss.nama_ok else ""), unsafe_allow_html=True)

    with kanan:
        if ss.nama_ok:
            with st.container(key=f"kartu_nama_{ss.nav}"):
                st.markdown(
                    f'<div class="lbl">BERHASIL MASUK</div><div class="oktxt">Selamat datang, '
                    f'<span class="hl">{html.escape(ss.nama)}</span>. ID sesimu sudah terisi di kartu.</div>',
                    unsafe_allow_html=True,
                )
                if st.button("LANJUT", key="btn_masuk"):
                    pindah_halaman("langkah")  # lanjut ke pop-up langkah kerja
                    st.rerun()
                if st.button("← Ganti nama", key="btn_kembali"):
                    ss.nama_ok = False
                    ss.nama = ""
                    ss.pop("input_nama", None)
                    st.rerun()
            return

        with st.container(key=f"kartu_nama_{ss.nav}"):
            st.markdown('<div class="lbl">NAMA KAMU</div>', unsafe_allow_html=True)
            isi = st.text_input(
                "Nama kamu", key="input_nama", max_chars=40, placeholder="Nama kamu",
                label_visibility="collapsed",
            )
            # baris error selalu ada (disembunyikan kalau tidak error) agar tinggi form tetap
            if ss.nama_error:
                getar_kolom_nama()
                st.markdown(f'<div class="errmsg" role="alert">{ALERT}Nama tidak boleh kosong.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<style></style>', unsafe_allow_html=True)
                st.markdown(f'<div class="errmsg sembunyi" aria-hidden="true">{ALERT}Nama tidak boleh kosong.</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="help">{LOCK}<span>Nama hanya untuk tampilan. Jawabanmu dicatat tanpa nama, hanya ID acak.</span></div>',
                unsafe_allow_html=True,
            )
            if st.button("MASUK", key="btn_masuk"):
                if not isi.strip():
                    ss.nama_error = True
                    ss.err_n += 1
                else:
                    ss.nama = isi.strip()  # hanya untuk tampilan, tidak masuk log
                    ss.nama_error = False
                    ss.nama_ok = True  # ID sesi (ss.sid) sudah dibuat di init_state
                st.rerun()
            if st.button("← Kembali", key="btn_kembali"):
                pindah_halaman("home")
                ss.nama_error = False
                st.rerun()




# =====================================================================
# HALAMAN LANGKAH KERJA (pengganti halaman intro app.py)
# Simulasi pesan pertama tampil diblur, di atasnya pop-up LANGKAH KERJA.
# Pemain harus mencentang persetujuan dulu sebelum MULAI SIMULASI.
# Sengaja TANPA animasi (cahaya berputar di border belum dipasang).
# =====================================================================
CSS_LANGKAH = """
<style>
/* simulasi di belakang pop-up */
.st-key-sim_blur {filter: blur(7px) brightness(.5); pointer-events: none; user-select: none;}
.popup-latar {position: fixed; inset: 0; z-index: 990; background: rgba(5,9,18,.55);}

/* pop-up: border tipis statis (tanpa animasi) */
.st-key-popup {
    position: fixed !important; z-index: 1000; top: 50%; left: 50%; transform: translate(-50%, -50%);
    width: min(620px, 92vw) !important; max-height: 92vh; padding: 1px !important; gap: 0 !important; border-radius: 26px;
    background: linear-gradient(135deg, #2EE59D, rgba(248,250,252,.35) 35%, rgba(248,250,252,.35) 65%, #38BDF8);
    box-shadow: 0 30px 80px rgba(0,0,0,.6);
}
.st-key-popup_isi {background: #131C31; border-radius: 25px; padding: 26px 30px 22px !important; gap: 12px !important; overflow: hidden;}
.pop-judul {font-size: clamp(24px, 2.6vw, 30px); margin: 0; padding-bottom: 14px; border-bottom: 1px solid #293548; text-align: left;}
.pop-list {max-height: min(46vh, 360px); overflow-y: auto; padding: 0 10px 18px 0; margin-bottom: 6px;
    -webkit-mask-image: linear-gradient(#000 88%, transparent); mask-image: linear-gradient(#000 88%, transparent); scrollbar-width: thin; scrollbar-color: #38BDF8 transparent;}
.pop-list::-webkit-scrollbar {width: 5px;} .pop-list::-webkit-scrollbar-thumb {background: #38BDF8; border-radius: 4px;}
.lk {display: flex; gap: 16px; padding: 14px 0; border-bottom: 1px solid #293548;}
.lk:last-child {border-bottom: 0;}
.lk .n {flex: none; width: 40px; height: 40px; border-radius: 12px; background: #0B1120; border: 1px solid #293548; display: flex; align-items: center; justify-content: center;
    font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #38BDF8;}
.lk h4 {margin: 0 0 4px; padding: 0; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; font-size: 16px; color: #F8FAFC;}
.lk p {margin: 0; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 14px; line-height: 1.55; color: #CBD5E1;}
.mini {display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px;}
.mini span {font-family: 'JetBrains Mono', monospace; font-size: 11px; padding: 3px 8px; border-radius: 999px;}
.mini .r {color: #F87171; border: 1px solid rgba(248,113,113,.5);} .mini .g {color: #34D399; border: 1px solid rgba(52,211,153,.5);}
.mini .b {color: #94A3B8; border: 1px solid #293548;}
.st-key-popup_isi [data-testid="stCheckbox"] label, .st-key-popup_isi [data-testid="stCheckbox"] p {
    font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 14px !important; font-weight: 500; color: #F8FAFC !important;}
/* kotak centang jadi hijau (Streamlit baru: label > div, Streamlit lama: baseweb) */
.st-key-popup_isi [data-testid="stCheckbox"] label > div:not([data-testid]),
.st-key-popup_isi [data-baseweb="checkbox"] > span:first-child {filter: hue-rotate(150deg) saturate(1.2) brightness(1.15);}
.st-key-btn_mulai_sim, .st-key-btn_mulai_sim .stButton, .st-key-btn_mulai_sim button {width: 100%;}
.st-key-btn_mulai_sim button {animation: none !important; background: #2EE59D !important; border: none !important;}
.st-key-btn_mulai_sim button:hover:not(:disabled) {background: #10B981 !important;}
.st-key-btn_mulai_sim button::after {display: none;}
.st-key-btn_mulai_sim button:disabled {background: #1E293B !important; border: 1px dashed #334155 !important; cursor: not-allowed;}
.st-key-btn_mulai_sim button:disabled * {color: #475569 !important;}
.pop-hint {text-align: center; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 12px; color: #94A3B8; margin-top: -4px;}
.glowtitle.pop-judul {animation: none !important;}
</style>
"""

LANGKAH_HTML = (
    '<div class="pop-list">'
    '<div class="lk"><div class="n">01</div><div><h4>Baca pesan simulasi</h4>'
    '<p>Kamu akan melihat beberapa pesan simulasi satu per satu.</p></div></div>'
    '<div class="lk"><div class="n">02</div><div><h4>Pilih indikator</h4>'
    '<p>Pilih ciri mencurigakan yang kamu temukan di pesan itu (boleh kosong).</p>'
    '<div class="mini"><span class="r">MENCURIGAKAN</span><span class="g">TIDAK MENCURIGAKAN</span></div></div></div>'
    '<div class="lk"><div class="n">03</div><div><h4>Pilih tindakan</h4>'
    '<p>Tentukan apa yang akan kamu lakukan dengan pesan itu.</p>'
    '<div class="mini"><span class="r">KLIK</span><span class="b">VERIFIKASI</span><span class="b">ABAIKAN</span><span class="g">LAPORKAN</span></div></div></div>'
    '<div class="lk"><div class="n">04</div><div><h4>Lihat skor dan risiko</h4>'
    '<p>Skor, penjelasan, dan kategori risikomu muncul di akhir permainan.</p></div></div>'
    '<div class="lk"><div class="n">!</div><div><h4>Soal data</h4>'
    '<p>Semua data di sini simulasi. Jangan memasukkan data asli apa pun. '
    'Jawabanmu dicatat tanpa nama (hanya ID acak) untuk keperluan tugas. Kamu boleh berhenti kapan saja.</p></div></div>'
    '</div>'
)


def pratinjau_pesan(sc):
    """Tampilan pesan pertama (hanya gambar, tanpa tombol) untuk latar yang diblur."""
    e = html.escape
    return (
        f'<div class="topbar"><b>Phishing Detective</b><span>{e(st.session_state.get("nama", ""))}</span></div>'
        f'<h3 style="color:#F8FAFC">Pesan 1 dari {len(st.session_state.order)}</h3>'
        f'<div style="background:#131C31;border:1px solid #293548;border-radius:20px;padding:20px;color:#CBD5E1">'
        f'<p><b>Dari:</b> {e(sc["from"])}</p><p><b>Subjek:</b> {e(sc["subject"])}</p>'
        f'<p>{e(sc["body"])}</p><p style="font-family:monospace">{e(sc["link_text"])}</p></div>'
    )


def halaman_langkahkerja(sc):
    # simulasi pesan pertama tampil diblur di belakang pop-up
    with st.container(key="sim_blur"):
        st.markdown(pratinjau_pesan(sc), unsafe_allow_html=True)
    st.markdown('<div class="popup-latar"></div>', unsafe_allow_html=True)

    with st.container(key="popup"):
        with st.container(key="popup_isi"):
            st.markdown('<div class="phisx-title glowtitle pop-judul">LANGKAH KERJA</div>' + LANGKAH_HTML,
                        unsafe_allow_html=True)
            setuju = st.checkbox("Saya sudah membaca dan setuju dengan aturan simulasi ini.", key="cek_setuju")
            if st.button("MULAI SIMULASI", key="btn_mulai_sim", disabled=not setuju):
                st.session_state.step = "email"  # sama seperti tombol Mulai di halaman intro lama
                st.rerun()
            if not setuju:
                st.markdown('<div class="pop-hint">Centang persetujuan dulu untuk melanjutkan</div>',
                            unsafe_allow_html=True)


# ---------- program utama ----------
def main():
    st.set_page_config(page_title="PhisX - Phishing Detective", page_icon="🎣", layout="wide")
    data = load_data()
    catalog = data["indikator"]
    skenario = data["skenario"]
    init_state(len(skenario))
    for k, v in {"nama": "", "nama_ok": False, "nama_error": False, "nav": 0, "err_n": 0}.items():
        st.session_state.setdefault(k, v)

    step = st.session_state.step
    if step in ("home", "nama"):
        # tampilan baru (tema PhisX) hanya untuk beranda dan halaman nama
        st.markdown(CSS_TEMA + CSS_ANIMASI + CSS_UTAMA + CSS_NAMA, unsafe_allow_html=True)
        if step == "home":
            halaman_utama()
        else:
            halaman_nama()
        return

    # halaman berikutnya tetap memakai tampilan lama
    # (layout "wide" memberi padding samping lebih besar; dikembalikan ke 1rem supaya lebarnya sama seperti dulu)
    st.markdown(CSS + "<style>.block-container{padding-left:1rem !important;padding-right:1rem !important;}</style>",
                unsafe_allow_html=True)
    if step in ("langkah", "intro"):
        # halaman intro lama diganti pop-up langkah kerja (tema baru, tanpa animasi)
        st.markdown(CSS_TEMA + CSS_LANGKAH, unsafe_allow_html=True)
        halaman_langkahkerja(skenario[st.session_state.order[0]])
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
