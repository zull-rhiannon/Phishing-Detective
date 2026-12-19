import html
import json
import random
import time
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st

BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "scenarios.json"
LOG_FILE = BASE / "logs" / "hasil.csv"
BATAS_DIAM_MENIT = 10  # tidak ada aktivitas selama ini -> sesi direset ke beranda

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
    True: {"abaikan": 3, "laporkan": 5, "verifikasi": 4, "klik_link": 0},  # verifikasi 5 -> 4
    False: {"abaikan": 1, "laporkan": 0, "verifikasi": 2, "klik_link": 3},  # verifikasi 3 -> 2
}
LOGIN_POINTS = {
    True: {"masuk": 0, "tutup": 3, "periksa_url": 4, "laporkan": 5},
    False: {"masuk": 3, "tutup": 1, "periksa_url": 3, "laporkan": 0},
}
BATAS_BENAR = 3  # poin keputusan minimal agar dianggap BENAR

# ---------- data, state, log ----------
def data_sah(data):
    """Cek bentuk scenarios.json: ada 'indikator' dan 'skenario', tiap skenario punya kunci wajib."""
    if not isinstance(data, dict):
        return False
    if not isinstance(data.get("indikator"), dict) or not data["indikator"]:
        return False
    sk = data.get("skenario")
    if not isinstance(sk, list) or not sk:
        return False
    wajib = {"id", "is_phishing", "indicators"}
    return all(isinstance(x, dict) and wajib <= set(x) for x in sk)


def load_data():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        st.error("File skenario hilang atau rusak. Pastikan ada data/scenarios.json.")
        st.stop()
    if not data_sah(data):
        st.error("Isi data/scenarios.json tidak lengkap (butuh 'indikator' dan 'skenario' yang berisi). Periksa filenya.")
        st.stop()
    return data


def init_state(n):
    if "step" not in st.session_state:
        st.session_state.step = "home"
        st.session_state.idx = 0
        st.session_state.sid = uuid.uuid4().hex[:6]  # ID acak, bukan nama
        st.session_state.order = random.sample(range(n), n)
        st.session_state.results = []
        st.session_state.cur = {}
    # kalau jumlah soal di scenarios.json berubah (mis. 3 -> 5), susun ulang urutannya
    if len(st.session_state.get("order", [])) != n:
        st.session_state.order = random.sample(range(n), n)
        st.session_state.idx = 0
        st.session_state.results = []


def write_log(sc_id, titik, tindakan, skor, hasil):
    # Kalau berkas log tidak bisa ditulis (izin, disk penuh, dsb), simulasi tetap jalan.
    try:
        LOG_FILE.parent.mkdir(exist_ok=True)
        baru = not LOG_FILE.exists()
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            if baru:
                f.write("waktu,nama_pengguna,id_sesi,id_skenario,titik,tindakan,skor,hasil\n")
            waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nama = st.session_state.get("nama", "Tidak diketahui")

            f.write(
                f"{waktu},{nama},{st.session_state.sid},"
                f"{sc_id},{titik},{tindakan},{skor},{hasil}\n"
            )
    except OSError:
        st.session_state.log_gagal = True


def cek_sesi_habis(n_skenario):
    """Batas waktu diam: kalau tidak ada interaksi > BATAS_DIAM_MENIT, progres dihapus dan kembali ke beranda.
    Streamlit hanya berjalan saat ada interaksi, jadi pengecekan terjadi pada klik berikutnya."""
    ss = st.session_state
    sekarang = time.time()
    akhir = ss.get("aktif_terakhir")
    ss.aktif_terakhir = sekarang
    if akhir is None or ss.get("step") in (None, "home", "end"):
        return
    if sekarang - akhir > BATAS_DIAM_MENIT * 60:
        for k in list(ss.keys()):
            del ss[k]
        init_state(n_skenario)
        ss.aktif_terakhir = sekarang
        ss.sesi_habis = True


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
        "benar_ind": cur.get("benar", []),
        "di_login": st.session_state.step == "login",  # tindakan diambil di halaman login palsu
        "salah": cur["salah"],
        "terlewat": cur["terlewat"],
    })
    st.session_state.step = "feedback"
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
# ANIMASI (salinan yang sama juga ada di file terpisah animasi.py)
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

/* cahaya yang berputar di border pop-up langkah kerja */
@property --putar {syntax: '<angle>'; initial-value: 0deg; inherits: false;}
@keyframes putarborder {to {--putar: 360deg;}}
.stApp .st-key-popup {
    background: conic-gradient(from var(--putar), rgba(248,250,252,.35) 0deg, rgba(248,250,252,.35) 270deg, #2EE59D 308deg, #38BDF8 338deg, rgba(248,250,252,.35) 360deg);
    animation: putarborder 4s linear infinite;
}
.stApp .st-key-popup::before {
    content: ""; position: absolute; inset: -1px; border-radius: 27px; z-index: -1; filter: blur(3px); opacity: .45; pointer-events: none;
    background: conic-gradient(from var(--putar), transparent 0deg, transparent 290deg, rgba(46,229,157,.7) 315deg, rgba(56,189,248,.7) 338deg, transparent 360deg);
    animation: putarborder 4s linear infinite;
}

/* kilau hijau tipis yang menyapu bagian atas halaman saat pindah halaman */
.kilau-atas {position: fixed; top: 0; left: -45%; width: 45%; height: 3px; z-index: 999999; pointer-events: none; opacity: 0;
    background: linear-gradient(90deg, transparent, rgba(46,229,157,.9), #F8FAFC, rgba(46,229,157,.9), transparent);
    box-shadow: 0 0 14px 2px rgba(46,229,157,.6);}
</style>
"""


def animasi_masuk():
    """Animasi pergantian halaman (dipakai beranda dan halaman nama).

    Nama @keyframes diberi akhiran nomor navigasi (nav). Nomor ini hanya naik saat pindah
    halaman, jadi animasi selalu diputar ulang setiap kali halaman dibuka (termasuk START
    kedua kali dan saat kembali ke beranda), tetapi tidak diputar ulang saat halaman yang
    sama dimuat ulang, misalnya waktu MASUK ditekan dengan nama kosong.
    Halaman simulasi sengaja tidak memanggil fungsi ini.
    """
    n = st.session_state.nav
    st.markdown(
        f"""<style>
@keyframes kilau{n} {{0% {{left: -45%; opacity: 0}} 10% {{opacity: 1}} 85% {{opacity: 1}} 100% {{left: 105%; opacity: 0}}}}
@keyframes pudar{n} {{from {{opacity: 0; transform: translateY(-10px)}} to {{opacity: 1; transform: none}}}}
@keyframes naik{n} {{from {{opacity: 0; transform: translateY(24px)}} to {{opacity: 1; transform: none}}}}
@keyframes geserkanan{n} {{from {{opacity: 0; transform: translateX(70px)}} to {{opacity: 1; transform: none}}}}
@keyframes jatuh{n} {{
0% {{transform: translateY(-115%) rotate(0deg); opacity: 0}}
12% {{opacity: 1}}
38% {{transform: translateY(0) rotate(0deg)}}
52% {{transform: translateY(0) rotate(5deg)}}
66% {{transform: translateY(0) rotate(-3.5deg)}}
79% {{transform: translateY(0) rotate(2deg)}}
90% {{transform: translateY(0) rotate(-0.8deg)}}
100% {{transform: translateY(0) rotate(0deg); opacity: 1}}
}}
.kilau-atas {{animation: kilau{n} 1.3s ease-out .1s 1 both;}}
.phisx-title, .sub2 {{animation: pudar{n} .9s ease-out both;}}
.phisx-title.glowtitle {{animation: pudar{n} .9s ease-out both, textshine 4s ease-in-out infinite, titleglow 3s ease-in-out infinite;}}
.sub2 {{animation-delay: .15s;}}
.steps {{animation: pudar{n} .7s ease-out both;}}
.phisx-panel {{animation: naik{n} .8s ease-out .15s both;}}
.phisx-text, .phisx-note {{animation: pudar{n} .8s ease-out .3s both;}}
.hang {{animation: jatuh{n} 1.9s cubic-bezier(.3,.7,.4,1) .1s both;}}
[class*="st-key-kartu_nama"] {{animation: geserkanan{n} .8s cubic-bezier(.2,.8,.3,1) .25s both;}}
</style><div class="kilau-atas"></div>""",
        unsafe_allow_html=True,
    )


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
    """Ganti halaman dan naikkan nomor navigasi supaya animasi masuk diputar lagi."""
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
    animasi_masuk()  # animasi pergantian halaman (lihat animasi.py)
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
    info_cek_data()
    animasi_masuk()  # animasi pergantian halaman (lihat animasi.py)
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
# Cahaya berputar di border pop-up diatur di animasi.py.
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
.st-key-btn_mulai_sim button {background: #2EE59D !important; border: none !important;}
.st-key-btn_mulai_sim button:hover:not(:disabled) {background: #10B981 !important;}
.st-key-btn_mulai_sim button:disabled {animation: none !important;}
.st-key-btn_mulai_sim button:disabled::after {display: none;}
.st-key-btn_mulai_sim button:disabled {background: #1E293B !important; border: 1px dashed #334155 !important; cursor: not-allowed;}
.st-key-btn_mulai_sim button:disabled * {color: #475569 !important;}
.pop-hint {text-align: center; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 12px; color: #94A3B8; margin-top: -4px;}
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
    """Pesan pertama (hanya gambar, tanpa tombol) untuk latar yang diblur di belakang pop-up."""
    return panel_pesan(sc)


def info_cek_data():
    """SEMENTARA untuk cek: menampilkan file skenario yang dibaca dan jumlah soalnya. Hapus kalau sudah beres."""
    try:
        d = json.load(open(DATA_FILE, encoding="utf-8"))
        ids = ", ".join(x.get("id", "?") for x in d.get("skenario", []))
        n = len(d.get("skenario", []))
    except Exception as e:
        ids, n = f"gagal dibaca: {e}", 0
        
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


# =====================================================================
# HALAMAN SIMULASI, LOGIN PALSU, UMPAN BALIK, HASIL AKHIR (tema baru)
# ID card diam di kiri (posisi sama dengan halaman nama, tanpa animasi jatuh),
# isi di kanan. Teks pesan simulasi putih neon supaya mudah dibaca.
# =====================================================================
CSS_SIM = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
/* judul halaman simulasi sedikit lebih kecil */
.sim-title {font-size: clamp(26px, 2.6vw, 36px); margin-bottom: 26px;}

/* progres di ID card */
.prog {width: 100%;}
.prog .t {display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: .08em; color: #94A3B8; margin-bottom: 6px;}
.prog .bar {height: 6px; border-radius: 6px; background: #1E293B; overflow: hidden;}
.prog .bar i {display: block; height: 100%; background: linear-gradient(90deg, #2EE59D, #38BDF8);}

/* panel umum: tabel tanpa garis bawaan Streamlit */
.spanel, .fake, .warn {font-family: 'Plus Jakarta Sans', sans-serif;}
.spanel table, .spanel tr, .spanel th, .spanel td {border: 0 !important; background: transparent !important;}
.msg td, .hs td {border-bottom: 1px solid #293548 !important;}
.msg tr:last-child td, .hs tr:last-child td {border-bottom: 0 !important;}
.hs td {font-family: 'Plus Jakarta Sans', sans-serif;}
.st-key-drop [data-testid="stMarkdownContainer"] {margin-bottom: 2px;}
/* panel umum */
.spanel {background: #131C31; border: 1px solid #293548; border-radius: 20px; padding: 20px 22px; margin-bottom: 14px;}
.slbl {font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: .12em; color: #94A3B8; margin: 0 0 10px;}

/* pesan simulasi: teks putih neon */
.msg {width: 100%; border-collapse: collapse;}
.msg td {padding: 10px 8px; border-bottom: 1px solid #293548; vertical-align: top;
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 15.5px; line-height: 1.6; color: #F8FAFC;
    text-shadow: 0 0 6px rgba(248,250,252,.45), 0 0 14px rgba(248,250,252,.15);}
.msg tr:last-child td {border-bottom: 0;}
.msg td.k {width: 92px; font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: .08em; color: #94A3B8; text-shadow: none;}
.msg .link {font-family: 'JetBrains Mono', monospace; font-size: 14px; color: #7DD3FC; text-shadow: 0 0 8px rgba(56,189,248,.55); word-break: break-all;}
.att {display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px; border-radius: 10px; background: #0B1120; border: 1px solid #293548;
    font-family: 'JetBrains Mono', monospace; font-size: 13px; color: #F8FAFC;}

/* ---- panel indikator dengan panah ---- */
.st-key-indbox {position: relative; gap: 8px !important; margin-bottom: 6px;}
.st-key-drop {position: absolute !important; left: 0; right: 0; bottom: calc(100% - 1px); z-index: 50;
    background: #131C31; border: 1px solid #38BDF8; border-bottom: 1px solid #293548; border-radius: 18px 18px 0 0;
    padding: 18px 20px 16px; gap: 8px !important; box-shadow: 0 -24px 60px rgba(0,0,0,.65), 0 0 24px rgba(56,189,248,.15);}
.st-key-drop .slbl {margin: 0;}
.st-key-pool, .st-key-pilih_drop, .st-key-pilih_bawah {flex-direction: row !important; flex-wrap: wrap; gap: 8px !important;}
.st-key-pool [data-testid="stElementContainer"], .st-key-pilih_drop [data-testid="stElementContainer"],
.st-key-pilih_bawah [data-testid="stElementContainer"] {width: auto !important; flex: none;}
.st-key-pool [data-testid="stElementContainer"]:has(.stButton), .st-key-pilih_drop [data-testid="stElementContainer"]:has(.stButton),
.st-key-pilih_bawah [data-testid="stElementContainer"]:has(.stButton) {width: auto !important;}
.kosong-pilih {font-family: 'Plus Jakarta Sans', sans-serif; font-size: 13px; color: #64748B;}

/* pil indikator (satu warna, tanpa petunjuk) */
[class*="st-key-pil_"] .stButton > button, [class*="st-key-del_"] .stButton > button {
    min-width: 0 !important; min-height: 0 !important; padding: 8px 14px !important; border-radius: 999px !important;
    background: rgba(56,189,248,.07) !important; border: 1px solid rgba(148,163,184,.55) !important; box-shadow: none !important; animation: none !important;}
[class*="st-key-del_"] .stButton > button {background: rgba(56,189,248,.12) !important; border-color: rgba(56,189,248,.6) !important;}
[class*="st-key-pil_"] .stButton > button::after, [class*="st-key-del_"] .stButton > button::after {display: none;}
[class*="st-key-pil_"] .stButton > button *, [class*="st-key-del_"] .stButton > button * {
    font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 13px !important; font-weight: 600 !important; letter-spacing: 0 !important; color: #E2E8F0 !important;}
[class*="st-key-pil_"] .stButton > button:hover {border-color: #38BDF8 !important; background: rgba(56,189,248,.16) !important;}
[class*="st-key-del_"] .stButton > button:hover {border-color: #F87171 !important;}

/* bar "PILIH INDIKATOR" + panah */
.st-key-btn_panah, .st-key-btn_panah .stButton, .st-key-btn_panah button {width: 100%;}
.st-key-btn_panah .stButton > button {min-height: 58px !important; padding: 0 20px !important; justify-content: space-between;
    background: #131C31 !important; border: 1px solid #293548 !important; border-radius: 16px !important; box-shadow: none !important; animation: none !important;}
.st-key-btn_panah .stButton > button::after {display: none;}
.st-key-btn_panah .stButton > button * {font-family: 'JetBrains Mono', monospace !important; font-size: 13px !important; letter-spacing: .12em !important; color: #F8FAFC !important;}
.st-key-btn_panah .stButton > button:hover {border-color: #38BDF8 !important;}
.st-key-indbox.buka .st-key-btn_panah .stButton > button, .panah-buka .stButton > button {border-color: #38BDF8 !important; border-radius: 0 0 16px 16px !important;}

/* pilihan tindakan: kotak 2 x 2 */
.st-key-tindakan {background: #131C31; border: 1px solid #293548; border-radius: 20px; padding: 18px 22px 20px;}
.st-key-tindakan [role="radiogroup"] {display: grid !important; grid-template-columns: 1fr 1fr; gap: 10px;}
.st-key-tindakan [role="radiogroup"] label {margin: 0; padding: 12px 14px; border-radius: 12px; background: #0B1120; border: 1px solid #293548;}
.st-key-tindakan [role="radiogroup"] label:has(input:checked) {border-color: #38BDF8; box-shadow: 0 0 12px rgba(56,189,248,.25);}
.st-key-tindakan [role="radiogroup"] p {font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 14.5px !important; font-weight: 600; color: #F8FAFC !important;}
.st-key-tindakan [data-testid="stWidgetLabel"] p {font-family: 'JetBrains Mono', monospace !important; font-size: 12px !important; letter-spacing: .12em; color: #94A3B8 !important; font-weight: 500;}

.st-key-btn_kirim, .st-key-btn_kirim .stButton, .st-key-btn_kirim button,
.st-key-btn_lanjut, .st-key-btn_lanjut .stButton, .st-key-btn_lanjut button,
.st-key-btn_agen, .st-key-btn_agen .stButton, .st-key-btn_agen button,
.st-key-btn_ulang, .st-key-btn_ulang .stButton, .st-key-btn_ulang button {width: 100%;}
.st-key-btn_ulang .stButton > button {background: none !important; border: 1px solid #38BDF8 !important; box-shadow: none !important; animation: none !important;}
.st-key-btn_ulang .stButton > button::after {display: none;}
.st-key-btn_ulang .stButton > button * {color: #38BDF8 !important;}
.sim-err {font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 600; font-size: 14px; color: #F87171; text-align: center;}

/* halaman login palsu */
.fake {background: #F8FAFC; border-radius: 16px; overflow: hidden; margin-bottom: 14px;}
.fake .url {display: flex; align-items: center; gap: 8px; padding: 10px 14px; background: #E2E8F0; font-family: 'JetBrains Mono', monospace; font-size: 13px; color: #334155;}
.fake .isi {padding: 22px 26px;}
.fake h3 {margin: 0 0 12px; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 20px; color: #0F172A;}
.fake .ban {padding: 10px 12px; border-radius: 10px; background: #FEE2E2; color: #B91C1C; font-size: 14px; font-weight: 600; margin-bottom: 12px;}
.fake .inp {padding: 11px 12px; border-radius: 10px; border: 1px solid #CBD5E1; background: #F1F5F9; color: #64748B; font-size: 14px; margin-bottom: 10px;}
.fake .btn {padding: 11px; border-radius: 10px; background: #1D4ED8; color: #fff; text-align: center; font-weight: 700; font-size: 14px;}
.warn {padding: 12px 14px; border-radius: 12px; background: rgba(251,191,36,.1); border: 1px solid rgba(251,191,36,.5); color: #FDE68A; font-size: 14px; margin-bottom: 14px;}

/* umpan balik */
.verdict {font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 26px; margin: 0 0 12px;}
.stats {display: grid; grid-template-columns: 1.7fr 1fr 1fr 1fr; gap: 10px; margin-bottom: 8px;}
.stats div {background: #0B1120; border: 1px solid #293548; border-radius: 14px; padding: 12px;}
.stats b {display: block; font-family: 'JetBrains Mono', monospace; font-size: 10.5px; letter-spacing: .1em; color: #94A3B8; margin-bottom: 6px; font-weight: 500;}
.stats span {font-family: 'Plus Jakarta Sans', sans-serif; font-size: 18px; font-weight: 700; color: #F8FAFC;}
.grp {margin: 14px 0 6px; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: .1em;}
.chips {display: flex; flex-wrap: wrap; gap: 8px;}
.chip {font-family: 'Plus Jakarta Sans', sans-serif; font-size: 13px; font-weight: 600; padding: 7px 12px; border-radius: 999px;}
.chip.ok {color: #BBF7D0; background: rgba(52,211,153,.12); border: 1px solid rgba(52,211,153,.7);}
.chip.bad {color: #FECACA; background: rgba(248,113,113,.14); border: 1px solid rgba(248,113,113,.75);}
.chip.miss {color: #FDE68A; background: rgba(251,191,36,.10); border: 1px dashed rgba(251,191,36,.8);}
.tidak {font-size: 13px; color: #64748B;}
.pj {margin-top: 16px; padding: 12px 14px; border-radius: 12px; background: #0B1120; border: 1px solid #293548; font-size: 14.5px; line-height: 1.65; color: #E2E8F0;}

/* hasil akhir */
.kat {font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: clamp(36px, 4.4vw, 54px); margin: 2px 0 6px;}
.ring {color: #CBD5E1; font-size: 15px;}
.ring b {color: #F8FAFC;}
.meter {display: flex; gap: 8px; margin: 12px 0 6px;}
.meter i {flex: 1; height: 10px; border-radius: 6px;}
.meter i.on {background: #2EE59D; box-shadow: 0 0 10px rgba(46,229,157,.6);}
.meter i.off {background: #F87171;}
.ket {font-size: 12px; color: #94A3B8;}
.hs {width: 100%; border-collapse: collapse;}
.hs td {padding: 9px 6px; border-bottom: 1px solid #293548; font-size: 13.5px; color: #E2E8F0; vertical-align: top;}
.hs tr:first-child td {font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: .08em; color: #94A3B8;}
.hs tr:last-child td {border-bottom: 0;}
.okt {color: #34D399; font-weight: 700;} .badt {color: #F87171; font-weight: 700;}
.tips {margin: 0; padding-left: 18px;} .tips li {margin: 5px 0; color: #E2E8F0; font-size: 14.5px;}

/* ===== REVISI v2: kotak lebih lebar, grid rapi ===== */
.st-key-tindakan [data-testid="stElementContainer"]:has(.stRadio), .st-key-tindakan .stRadio, .st-key-tindakan [role="radiogroup"] {width: 100% !important; max-width: none !important;}
.st-key-tindakan [role="radiogroup"] > label {flex: none !important; max-width: none !important;}
[class*="st-key-pil_"] .stButton > button > div, [class*="st-key-del_"] .stButton > button > div,
[class*="st-key-pil_"] [data-testid="stMarkdownContainer"], [class*="st-key-del_"] [data-testid="stMarkdownContainer"] {justify-content: flex-start !important; text-align: left !important; width: 100%;}
.block-container {max-width: 1320px !important;}
.st-key-pool, .st-key-pilih_drop, .st-key-pilih_bawah {display: grid !important; grid-template-columns: 1fr 1fr; gap: 10px !important;}
.st-key-pool [data-testid="stElementContainer"], .st-key-pilih_drop [data-testid="stElementContainer"],
.st-key-pilih_bawah [data-testid="stElementContainer"] {width: 100% !important;}
.st-key-pool .stButton, .st-key-pool .stButton > button, .st-key-pilih_drop .stButton, .st-key-pilih_drop .stButton > button,
.st-key-pilih_bawah .stButton, .st-key-pilih_bawah .stButton > button {width: 100% !important; height: 100% !important;}
[class*="st-key-pil_"] .stButton > button, [class*="st-key-del_"] .stButton > button {
    min-height: 48px !important; border-radius: 12px !important; justify-content: flex-start !important; text-align: left !important; padding: 10px 16px !important;}
[class*="st-key-pil_"] .stButton > button p, [class*="st-key-del_"] .stButton > button p {text-align: left !important;}
.st-key-pool [data-testid="stElementContainer"]:has(.kosong-pilih), .st-key-pilih_drop [data-testid="stElementContainer"]:has(.kosong-pilih),
.st-key-pilih_bawah [data-testid="stElementContainer"]:has(.kosong-pilih) {grid-column: 1 / -1;}
.st-key-tindakan [role="radiogroup"] {grid-template-columns: 1fr 1fr !important; grid-auto-rows: 1fr; gap: 12px !important;}
.st-key-tindakan [role="radiogroup"] label {width: 100% !important; height: 100%; min-height: 56px; box-sizing: border-box; display: flex !important; align-items: center; padding: 12px 16px !important;}

.phisx-header {padding: 7px 0; margin-bottom: 8px; flex: none;}
.steps {gap: 8px; margin-bottom: 10px; flex: none;}
.steps .stp {font-size: 10px; gap: 6px;}
.steps .ln {width: 18px;}
.sim-title {font-size: clamp(21px, 2.5vw, 32px); line-height: 1.1; margin-bottom: 10px; flex: none;}
.st-key-tindakan {padding: 10px 14px 12px;}
.st-key-tindakan [role="radiogroup"] {gap: 8px !important;}
.st-key-tindakan [role="radiogroup"] label {min-height: 46px; padding: 8px 11px !important;}
.spanel {padding: 12px 16px; margin-bottom: 8px;}
.msg td {padding: 6px 7px; font-size: 14px; line-height: 1.4;}
.st-key-btn_panah .stButton > button {min-height: 46px !important;}
.st-key-btn_kirim .stButton > button, .st-key-btn_lanjut .stButton > button,
.st-key-btn_agen .stButton > button, .st-key-btn_ulang .stButton > button {min-height: 44px;}
.warn {padding: 8px 12px; margin-bottom: 8px;}
.fake {margin-bottom: 8px;}
.fake .isi {padding: 14px 18px;}
.grp {margin: 8px 0 4px;}
.pj {margin-top: 9px; padding: 9px 11px; font-size: 13px; line-height: 1.45;}
.stats {gap: 7px;}
.stats div {padding: 8px;}
.kat {font-size: clamp(30px, 4vw, 46px);}
.hs td {padding: 6px 5px; font-size: 12px;}
.tips li {margin: 3px 0; font-size: 13px;}

@media (max-width: 700px) {
    .block-container {padding: 6px 10px 8px !important;}
    .phisx-header {padding: 4px 0; margin-bottom: 5px;}
    .phisx-header .logo {font-size: 19px;}
    .phisx-header .sub {font-size: 9px;}
    .steps {gap: 4px; margin-bottom: 6px;}
    .steps .stp {font-size: 8px; gap: 3px; letter-spacing: .02em;}
    .steps .ln {width: 7px;}
    .steps .dot {width: 6px; height: 6px;}
    .sim-title {font-size: clamp(19px, 5vw, 25px); margin-bottom: 7px;}
    .spanel {padding: 9px 10px; margin-bottom: 6px; border-radius: 14px;}
    .slbl {font-size: 10px; margin-bottom: 5px;}
    .msg td {padding: 4px 4px; font-size: 12px; line-height: 1.28;}
    .msg td.k {width: 64px; font-size: 9px; letter-spacing: .02em;}
    .msg .link {font-size: 11px;}
    .att {font-size: 10px; padding: 4px 7px;}
    .st-key-indbox {gap: 4px !important; margin-bottom: 3px;}
    .st-key-btn_panah .stButton > button {min-height: 40px !important; padding: 0 10px !important;}
    .st-key-btn_panah .stButton > button * {font-size: 10px !important; letter-spacing: .04em !important;}
    .st-key-tindakan {padding: 8px 9px 9px; border-radius: 14px;}
    .st-key-tindakan [data-testid="stWidgetLabel"] p {font-size: 9px !important; letter-spacing: .04em;}
    .st-key-tindakan [role="radiogroup"] {gap: 6px !important;}
    .st-key-tindakan [role="radiogroup"] label {min-height: 38px; padding: 6px 8px !important; border-radius: 9px;}
    .st-key-tindakan [role="radiogroup"] p {font-size: 11px !important; line-height: 1.2;}
    .st-key-btn_kirim .stButton > button, .st-key-btn_lanjut .stButton > button,
    .st-key-btn_agen .stButton > button, .st-key-btn_ulang .stButton > button {min-height: 38px;}
    .stButton > button * {font-size: 14px !important;}
    .warn {font-size: 12px; padding: 7px 9px; margin-bottom: 6px;}
    .fake .url {font-size: 10px; padding: 7px 9px; overflow-wrap: anywhere;}
    .fake .isi {padding: 10px 12px;}
    .fake h3 {font-size: 16px; margin-bottom: 7px;}
    .fake .ban, .fake .inp, .fake .btn {font-size: 12px; padding: 8px 9px; margin-bottom: 6px;}
    .fake .isi > div:last-child {font-size: 10px !important; margin-top: 6px !important;}
    .verdict {font-size: 20px; margin-bottom: 6px;}
    .stats {grid-template-columns: 1fr 1fr; gap: 5px;}
    .stats div {padding: 6px; border-radius: 9px;}
    .stats b {font-size: 8px; margin-bottom: 3px;}
    .stats span {font-size: 14px;}
    .grp {font-size: 9px; margin: 6px 0 3px;}
    .chips {gap: 4px;}
    .chip {font-size: 10px; padding: 4px 7px;}
    .pj {margin-top: 6px; padding: 7px 8px; font-size: 11px; line-height: 1.3;}
    .kat {font-size: 30px;}
    .ring {font-size: 12px;}
    .meter {gap: 4px; margin: 7px 0 4px;}
    .meter i {height: 7px;}
    .ket {font-size: 9px;}
    .hs td {padding: 4px 3px; font-size: 9px; line-height: 1.2; overflow-wrap: anywhere;}
    .hs tr:first-child td {font-size: 8px; letter-spacing: 0;}
    .tips {padding-left: 14px;}
    .tips li {font-size: 11px; line-height: 1.25; margin: 2px 0;}
}

@media (max-height: 760px) {
    .block-container {padding-top: 4px !important; padding-bottom: 5px !important;}
    .phisx-header {padding: 3px 0; margin-bottom: 4px;}
    .steps {margin-bottom: 4px;}
    .sim-title {margin-bottom: 5px;}
    .spanel {padding-top: 7px; padding-bottom: 7px; margin-bottom: 5px;}
    .msg td {padding-top: 3px; padding-bottom: 3px;}
    .st-key-tindakan {padding-top: 6px; padding-bottom: 7px;}
    .stats div {padding: 5px;}
    .grp {margin-top: 4px;}
    .pj {margin-top: 4px; padding: 6px 8px;}
}

/* Scrollable simulation, feedback, login and results pages. */
:root {
    --bg: #0B1120;
    --s1: #111A2E;
    --s2: #16223A;
    --bd: rgba(148,163,184,.16);
    --bd2: rgba(148,163,184,.28);
    --tx: #E6EDF7;
    --mu: #8FA3BF;
    --ac: #34F5A0;
    --ac2: #38BDF8;
    --dg: #F87171;
    --wn: #FBBF24;
}
html {
    height: auto !important;
    overflow-x: hidden !important;
    background: var(--bg);
}
body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    height: auto !important;
    min-height: 100dvh !important;
    max-height: none !important;
    overflow-x: hidden !important;
    overflow-y: visible !important;
    touch-action: pan-y;
}
body {overflow-y: auto !important;}
body {
    padding-bottom: 56px !important;
    color: var(--tx);
    font-family: Inter, 'Plus Jakarta Sans', sans-serif;
    background: radial-gradient(900px 400px at 50% -80px, rgba(52,245,160,.10), transparent 70%), var(--bg);
}
.stApp::before {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background-image: linear-gradient(rgba(56,189,248,.045) 1px, transparent 1px),
        linear-gradient(90deg, rgba(56,189,248,.045) 1px, transparent 1px);
    background-size: 44px 44px;
    animation: none !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    position: relative;
    z-index: 1;
    background: transparent !important;
}
.block-container {
    box-sizing: border-box;
    width: 100%;
    max-width: 1248px !important;
    height: auto !important;
    min-height: 100dvh !important;
    max-height: none !important;
    overflow: visible !important;
    display: block !important;
    padding: 8px 24px 56px !important;
}
.phisx-header {
    min-height: 64px;
    padding: 0;
    margin: 0;
    border-bottom: 1px solid var(--bd);
}
.phisx-header .logo {
    color: var(--ac);
    font-family: Montserrat, sans-serif;
    font-size: 20px;
}
.phisx-header .kode {
    color: var(--ac2);
    font-family: 'JetBrains Mono', monospace;
    font-size: 20px;
    text-shadow: 0 0 12px rgba(56,189,248,.35);
    animation: none !important;
}
.phisx-header .sub {
    color: var(--mu);
    font: 11px 'JetBrains Mono', monospace;
    letter-spacing: .14em;
}
.neon {text-shadow: 0 0 14px rgba(52,245,160,.3); animation: none !important;}
.steps {
    gap: 14px;
    margin: 22px auto 0;
    color: var(--mu);
}
.steps .stp {font: 11px 'JetBrains Mono', monospace; letter-spacing: .14em;}
.steps .stp.done {color: var(--ac);}
.steps .stp.on {color: var(--ac2);}
.steps .ln {width: 36px; background: var(--bd2);}
.steps .dot {width: 7px; height: 7px; box-shadow: none; animation: none;}
.sim-title {
    margin: 20px 0 24px;
    color: var(--ac);
    font: 800 34px/1.2 Montserrat, sans-serif;
    letter-spacing: .01em;
    text-shadow: 0 0 12px rgba(52,245,160,.25);
    background: none;
    -webkit-text-fill-color: var(--ac);
    animation: none !important;
}
.spanel {
    box-sizing: border-box;
    background: var(--s1);
    border: 1px solid var(--bd);
    border-radius: 20px;
    padding: 28px 30px;
    margin: 0 0 16px;
    box-shadow: 0 8px 30px rgba(0,0,0,.35);
    color: var(--tx);
    font-family: Inter, sans-serif;
}
.slbl, .lbl {
    color: var(--mu);
    font: 11.5px 'JetBrains Mono', monospace;
    letter-spacing: .14em;
    text-transform: uppercase;
}
.spanel table, .spanel tr, .spanel th, .spanel td {background: transparent !important;}
.st-key-login_layout, .st-key-feedback_layout, .st-key-results_layout {
    width: 100%;
    min-width: 0;
    margin: 0 auto;
}
.st-key-login_layout, .st-key-feedback_layout {max-width: 720px;}
.st-key-results_layout {max-width: 920px;}
.st-key-login_layout .warn {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 16px;
    border-radius: 12px;
    margin: 0 0 16px;
    background: rgba(251,191,36,.08);
    border: 1px solid rgba(251,191,36,.28);
    color: #F6D77B;
}
.st-key-login_layout .fake {
    margin: 0 0 16px;
    border: 1px solid var(--bd2);
    border-radius: 16px;
    box-shadow: 0 8px 30px rgba(0,0,0,.4);
}
.st-key-login_layout .fake .url {overflow-wrap: anywhere;}
.st-key-login_layout .fake .isi {padding: 26px 30px 22px;}
.st-key-login_layout .st-key-tindakan {
    box-sizing: border-box;
    padding: 24px 26px;
    border: 1px solid var(--bd);
    border-radius: 20px;
    background: var(--s1);
    box-shadow: 0 8px 30px rgba(0,0,0,.35);
}
.st-key-tindakan [data-testid="stWidgetLabel"] {margin-bottom: 16px;}
.st-key-tindakan [data-testid="stWidgetLabel"] p {
    margin: 0;
    color: var(--mu) !important;
    font: 11.5px 'JetBrains Mono', monospace !important;
    letter-spacing: .14em;
}
.st-key-tindakan [role="radiogroup"] {
    grid-template-columns: repeat(2, minmax(0,1fr)) !important;
    grid-auto-rows: 1fr;
    gap: 12px !important;
}
.st-key-tindakan [role="radiogroup"] label,
.st-key-tindakan [role="radio"] {
    min-width: 0;
    min-height: 56px;
    height: 100%;
    display: flex !important;
    align-items: center;
    margin: 0;
    padding: 10px 14px !important;
    border: 1px solid var(--bd);
    border-radius: 14px;
    background: var(--s2);
}
.st-key-tindakan [role="radiogroup"] label:has(input:checked),
.st-key-tindakan [role="radio"][aria-checked="true"] {
    border-color: var(--ac);
    background: rgba(52,245,160,.08);
}
.st-key-tindakan [role="radiogroup"] label:hover,
.st-key-tindakan [role="radio"]:hover {border-color: var(--bd2);}
.st-key-tindakan [role="radiogroup"] p,
.st-key-tindakan [role="radio"] p {
    margin: 0;
    color: var(--tx) !important;
    font: 500 14px/1.35 Inter, sans-serif !important;
    overflow-wrap: anywhere;
}
.st-key-login_layout .st-key-btn_kirim,
.st-key-feedback_layout .st-key-btn_lanjut,
.st-key-results_layout .st-key-btn_agen,
.st-key-results_layout .st-key-btn_ulang {width: 100%; margin-top: 20px;}
.st-key-login_layout .st-key-btn_kirim .stButton,
.st-key-login_layout .st-key-btn_kirim .stButton > button,
.st-key-feedback_layout .st-key-btn_lanjut .stButton,
.st-key-feedback_layout .st-key-btn_lanjut .stButton > button,
.st-key-results_layout .stButton,
.st-key-results_layout .stButton > button {width: 100%;}
.st-key-login_layout .st-key-btn_kirim .stButton > button,
.st-key-feedback_layout .st-key-btn_lanjut .stButton > button,
.st-key-results_layout .st-key-btn_agen .stButton > button {
    min-width: 0;
    min-height: 52px;
    border: 0;
    border-radius: 14px;
    background: var(--ac) !important;
    box-shadow: 0 6px 18px rgba(52,245,160,.18);
    animation: none !important;
}
.st-key-login_layout .st-key-btn_kirim .stButton > button::after,
.st-key-feedback_layout .st-key-btn_lanjut .stButton > button::after,
.st-key-results_layout .stButton > button::after {display: none;}
.st-key-login_layout .st-key-btn_kirim .stButton > button *,
.st-key-feedback_layout .st-key-btn_lanjut .stButton > button *,
.st-key-results_layout .st-key-btn_agen .stButton > button * {
    color: #062014 !important;
    font: 700 14px 'JetBrains Mono', monospace !important;
    letter-spacing: .14em;
}
.st-key-results_layout .st-key-btn_ulang .stButton > button {
    min-width: 0;
    min-height: 52px;
    border: 1px solid var(--ac2) !important;
    border-radius: 14px;
    background: transparent !important;
    box-shadow: none;
    animation: none !important;
}
.st-key-results_layout .st-key-btn_ulang .stButton > button * {color: var(--ac2) !important;}
.st-key-results_layout .st-key-btn_ulang .stButton > button::after {display: none;}
.st-key-login_layout .sim-err {margin: 10px 0 0;}
.st-key-feedback_layout .hang {width: 100%; margin: 0 0 16px;}
.st-key-feedback_layout .idcard {
    width: 100%; max-width: none; min-height: 0; height: auto;
    flex-direction: row; flex-wrap: wrap; justify-content: flex-start; align-items: center;
    gap: 8px 14px; padding: 12px 18px;
    border: 1px solid var(--bd); border-radius: 16px;
    background: var(--s1); box-shadow: 0 8px 30px rgba(0,0,0,.35);
}
.st-key-feedback_layout .idtitle {font-size: 10px; color: var(--mu);}
.st-key-feedback_layout .avatar {width: 48px; height: 48px; flex: none; background: var(--s2);}
.st-key-feedback_layout .avatar svg {width: 30px; height: 30px;}
.st-key-feedback_layout .idname {font: 800 16px Montserrat, sans-serif;}
.st-key-feedback_layout .idstat {font-size: 12px; color: var(--ac);}
.st-key-feedback_layout .idrow {width: auto; margin-left: auto; padding: 0; border: 0; gap: 8px;}
.st-key-feedback_layout .idrow .l {font-size: 10px;}
.st-key-feedback_layout .idrow .v {font-size: 12px;}
.st-key-feedback_layout .prog {width: 142px;}
.st-key-feedback_layout .prog .t {font-size: 9px; margin-bottom: 4px;}
.st-key-feedback_layout .prog .bar {height: 7px;}
.st-key-feedback_layout .spanel {margin-bottom: 0;}
.st-key-feedback_layout .verdict {
    margin: 10px 0 20px;
    font: 800 26px/1.2 Montserrat, sans-serif;
}
.st-key-feedback_layout .stats {
    grid-template-columns: repeat(3, minmax(0,1fr));
    gap: 12px;
    margin-bottom: 8px;
}
.st-key-feedback_layout .stats > div {
    min-width: 0;
    padding: 14px;
    border-radius: 14px;
    background: var(--s2);
    border: 1px solid var(--bd);
    overflow-wrap: anywhere;
}
.st-key-feedback_layout .stats > div:first-child {grid-column: 1 / -1;}
.st-key-feedback_layout .stats b {font-size: 11px; color: var(--mu);}
.st-key-feedback_layout .stats span {font: 700 22px Inter, sans-serif; color: var(--tx);}
.st-key-feedback_layout .stats > div:first-child span {font: 600 15px/1.4 Inter, sans-serif;}
.st-key-feedback_layout .grp {margin: 18px 0 7px; font-size: 11px; letter-spacing: .12em;}
.st-key-feedback_layout .chips {gap: 8px;}
.st-key-feedback_layout .chip {overflow-wrap: anywhere;}
.st-key-feedback_layout .pj {
    margin-top: 24px; padding: 18px 20px; border: 1px solid var(--bd);
    border-radius: 14px; background: var(--s2); color: var(--tx);
    font: 15px/1.65 Inter, sans-serif;
}
.st-key-results_layout .spanel {margin-bottom: 16px;}
.st-key-results_layout .kat {
    margin: 10px 0 14px;
    font: 800 40px/1.15 Montserrat, sans-serif;
    overflow-wrap: anywhere;
}
.st-key-results_layout .ring {font: 15px Inter, sans-serif; color: var(--tx);}
.st-key-results_layout .meter {gap: 8px; margin: 18px 0 12px;}
.st-key-results_layout .meter i {height: 8px; border-radius: 99px;}
.st-key-results_layout .meter i.on {background: var(--ac); box-shadow: none;}
.st-key-results_layout .meter i.off {background: var(--dg);}
.st-key-results_layout .ket {font: 12.5px Inter, sans-serif; color: var(--mu);}
.st-key-results_layout .table-wrap {width: 100%; overflow-x: auto;}
.st-key-results_layout .hs {width: 100%; table-layout: fixed; border-collapse: collapse; margin-top: 14px;}
.st-key-results_layout .hs td {
    padding: 11px 8px;
    border-bottom: 1px solid var(--bd) !important;
    color: var(--tx);
    font: 14px/1.45 Inter, sans-serif;
    vertical-align: top;
    overflow-wrap: anywhere;
    word-break: normal;
}
.st-key-results_layout .hs tr:first-child td {
    padding-bottom: 10px;
    border-bottom: 1px solid var(--bd2) !important;
    color: var(--mu);
    font: 11px 'JetBrains Mono', monospace;
    letter-spacing: .08em;
}
.st-key-results_layout .hs td:nth-child(1) {width: 48px; font: 12px 'JetBrains Mono', monospace; color: var(--mu);}
.st-key-results_layout .hs td:nth-child(2) {width: 34%;}
.st-key-results_layout .hs td:nth-child(3) {width: 88px;}
.st-key-results_layout .hs td:nth-child(4) {width: 25%;}
.st-key-results_layout .hs td:nth-child(5) {width: 76px;}
.st-key-results_layout .hs td:nth-child(6) {width: 94px;}
.st-key-results_layout .badge {display: inline-block; padding: 3px 9px; border-radius: 99px; font-size: 12px; font-weight: 600; white-space: nowrap;}
.st-key-results_layout .badge.b {background: rgba(52,245,160,.12); color: var(--ac);}
.st-key-results_layout .badge.s {background: rgba(248,113,113,.14); color: var(--dg);}
.st-key-results_layout .tips {margin: 14px 0 0; padding-left: 20px; font: 15px/1.7 Inter, sans-serif;}
.st-key-results_layout .tips li {margin-bottom: 10px; overflow-wrap: anywhere;}
.st-key-results_layout .tips li::marker {color: var(--ac2);}
@media (max-width: 1023px) {
    .block-container {padding-left: 20px !important; padding-right: 20px !important;}
    .st-key-login_layout .fake .isi {padding: 22px 24px;}
}
@media (max-width: 639px) {
    .block-container {padding: 8px 16px 56px !important;}
    .phisx-header {min-height: 50px;}
    .phisx-header .logo {font-size: 17px;}
    .phisx-header .sub {font-size: 8px; letter-spacing: .06em;}
    .phisx-header .kode {font-size: 14px;}
    .steps {gap: 5px; margin-top: 14px; flex-wrap: wrap;}
    .steps .stp {font-size: 8px; letter-spacing: .02em;}
    .steps .ln {width: 8px;}
    .sim-title {font-size: 27px; margin: 16px 0 18px;}
    .spanel {padding: 18px 16px; border-radius: 16px;}
    .st-key-tindakan [role="radiogroup"] {grid-template-columns: 1fr !important;}
    .st-key-login_layout .st-key-tindakan {padding: 18px 16px;}
    .st-key-login_layout .st-key-tindakan [role="radiogroup"] {grid-template-columns: 1fr !important;}
    .st-key-feedback_layout .idcard {gap: 8px 10px; padding: 12px;}
    .st-key-feedback_layout .idrow {margin-left: 0;}
    .st-key-feedback_layout .prog {width: 100%;}
    .st-key-feedback_layout .verdict {font-size: 21px;}
    .st-key-feedback_layout .stats {gap: 8px;}
    .st-key-feedback_layout .stats > div {padding: 10px;}
    .st-key-feedback_layout .stats > div:not(:first-child) span {font-size: 18px;}
    .st-key-results_layout .kat {font-size: 31px;}
    .st-key-results_layout .ring {font-size: 13px; line-height: 1.5;}
    .st-key-results_layout .hs {min-width: 700px;}
    .st-key-results_layout .hs td {padding: 8px 6px; font-size: 12px;}
    .st-key-results_layout .hs tr:first-child td {font-size: 10px;}
}
</style>
"""
CSS_EMAIL = """
<style>
:root {
    --bg: #0B1120;
    --bg-grid: rgba(56,189,248,0.04);
    --surface-1: #111A2E;
    --surface-2: #16223A;
    --border: rgba(148,163,184,0.16);
    --border-strong: rgba(148,163,184,0.28);
    --text: #E6EDF7;
    --text-muted: #8FA3BF;
    --accent: #34F5A0;
    --accent-2: #38BDF8;
    --danger: #F87171;
    --radius-lg: 20px;
    --radius-md: 14px;
    --radius-sm: 10px;
    --shadow-card: 0 8px 30px rgba(0,0,0,0.35);
}

/* Email simulation scope: keep the background decorative and behind content. */
html:has(.st-key-email_layout),
body:has(.st-key-email_layout),
body:has(.st-key-email_layout) [data-testid="stAppViewContainer"],
body:has(.st-key-email_layout) [data-testid="stMain"],
body:has(.st-key-email_layout) section.main {
    height: auto !important;
    min-height: 100% !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
}
body:has(.st-key-email_layout) .stApp::before {
    z-index: 0;
    opacity: .22;
    background-image:
        linear-gradient(var(--bg-grid) 1px, transparent 1px),
        linear-gradient(90deg, var(--bg-grid) 1px, transparent 1px);
    animation: none !important;
}
body:has(.st-key-email_layout) [data-testid="stAppViewContainer"],
body:has(.st-key-email_layout) [data-testid="stMain"],
body:has(.st-key-email_layout) section.main {
    position: relative;
    z-index: 1;
    background: transparent;
}
body:has(.st-key-email_layout) .block-container {
    box-sizing: border-box;
    width: 100%;
    max-width: 1248px !important;
    height: auto !important;
    min-height: 100dvh !important;
    max-height: none !important;
    overflow: visible !important;
    display: block !important;
    padding: 8px 24px 18px !important;
}
body:has(.st-key-email_layout) .phisx-header {
    min-height: 64px;
    padding: 0;
    margin: 0;
    border-bottom: 1px solid var(--border);
}
body:has(.st-key-email_layout) .phisx-header .logo {
    color: var(--accent);
    font-family: Montserrat, sans-serif;
    font-size: 20px;
}
body:has(.st-key-email_layout) .phisx-header .sub {color: var(--text-muted); font-size: 11px;}
body:has(.st-key-email_layout) .phisx-header .kode {
    color: var(--accent-2);
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    text-shadow: 0 0 8px rgba(56,189,248,.22);
    animation: none !important;
}
body:has(.st-key-email_layout) .neon {text-shadow: none; animation: none !important;}
body:has(.st-key-email_layout) .steps {
    gap: 14px;
    margin: 22px auto 0;
}
body:has(.st-key-email_layout) .steps .stp {
    gap: 7px;
    color: var(--text-muted);
    font-size: 11px;
}
body:has(.st-key-email_layout) .steps .stp.on {color: var(--accent-2);}
body:has(.st-key-email_layout) .steps .stp.done {color: var(--accent);}
body:has(.st-key-email_layout) .steps .ln {width: 36px; background: var(--border-strong);}
body:has(.st-key-email_layout) .steps .dot {width: 7px; height: 7px; box-shadow: none;}
body:has(.st-key-email_layout) .sim-title {
    margin: 20px 0 24px;
    color: var(--accent);
    font-family: Montserrat, sans-serif;
    font-size: 34px;
    font-weight: 800;
    line-height: 1.2;
    text-shadow: 0 0 12px rgba(52,245,160,.25);
    background: none;
    -webkit-text-fill-color: var(--accent);
    animation: none !important;
}
.st-key-email_layout {display: flex; flex-direction: column; gap: 14px; min-width: 0;}
.st-key-email_top, .st-key-email_bottom {width: 100%; min-width: 0;}
.st-key-email_top [data-testid="stHorizontalBlock"],
.st-key-email_bottom [data-testid="stHorizontalBlock"] {
    align-items: stretch;
    gap: 20px;
}
.st-key-email_top [data-testid="column"],
.st-key-email_bottom [data-testid="column"] {min-width: 0;}
.st-key-email_top [data-testid="column"] > div,
.st-key-email_bottom [data-testid="column"] > div {height: 100%;}
.st-key-message_panel, .st-key-agent_panel, .st-key-tindakan, .st-key-indicator_panel {
    box-sizing: border-box;
    height: 100%;
    min-width: 0;
    border-radius: var(--radius-lg);
}
.st-key-message_panel .spanel {
    box-sizing: border-box;
    min-height: 0;
    height: 100%;
    margin: 0;
    padding: 28px 30px;
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    background: var(--surface-1);
    box-shadow: var(--shadow-card);
}
.st-key-message_panel .slbl,
.st-key-indicator_panel .slbl,
.st-key-tindakan [data-testid="stWidgetLabel"] p {
    color: var(--text-muted) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    letter-spacing: .08em !important;
    line-height: 1.35;
}
.st-key-message_panel .slbl {margin: 0 0 8px;}
.st-key-message_panel .msg {table-layout: fixed;}
.st-key-message_panel .msg td {
    padding: 9px 8px;
    border-bottom: 1px solid var(--border) !important;
    color: var(--text);
    font-size: 15px;
    line-height: 1.55;
    text-shadow: none;
    overflow-wrap: anywhere;
}
.st-key-message_panel .msg tr:last-child td {border-bottom: 0 !important;}
.st-key-message_panel .msg td.k {
    width: 96px;
    color: var(--text-muted);
    font-size: 12px;
    letter-spacing: .08em;
}
.st-key-message_panel .msg .link {
    display: inline-block;
    max-width: 100%;
    padding: 7px 10px;
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    background: var(--surface-2);
    color: var(--accent-2);
    font-size: 12px;
    line-height: 1.45;
    text-shadow: none;
    overflow-wrap: anywhere;
    word-break: break-word;
}
.st-key-message_panel .att {
    max-width: 100%;
    background: var(--surface-2);
    border-color: var(--border);
    color: var(--text);
    overflow-wrap: anywhere;
}
.st-key-agent_panel {
    display: flex;
    align-items: stretch;
    justify-content: stretch;
    min-height: 0;
    padding: 0;
    border: 0;
    background: transparent;
}
.st-key-agent_panel .hang {width: 100%; height: 100%;}
.st-key-agent_panel .idcard {
    box-sizing: border-box;
    width: 100%;
    max-width: none;
    height: 100%;
    min-height: 100%;
    justify-content: center;
    gap: 10px;
    padding: 18px;
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    background: var(--surface-1);
    box-shadow: var(--shadow-card);
    transition: border-color 180ms ease, transform 180ms ease;
}
.st-key-agent_panel .idcard:hover {border-color: var(--border-strong); transform: translateY(-1px);}
.st-key-agent_panel .idtitle {color: var(--accent-2); font-size: 11px; letter-spacing: .12em;}
.st-key-agent_panel .avatar {
    width: 72px;
    height: 72px;
    flex: none;
    border-color: var(--accent);
    background: var(--surface-2);
    box-shadow: 0 0 15px rgba(52,245,160,.16);
}
.st-key-agent_panel .avatar svg {width: 50px; height: 50px;}
.st-key-agent_panel .idname {color: var(--text); font-size: 20px;}
.st-key-agent_panel .idstat.ok {color: var(--text-muted);}
.st-key-agent_panel .idstat .dot.hijau {background: var(--accent); box-shadow: none;}
.st-key-agent_panel .idrow {padding-top: 9px; border-top-color: var(--border);}
.st-key-agent_panel .idrow .l {color: var(--text-muted); font-size: 11px;}
.st-key-agent_panel .idrow .v {color: var(--accent-2); font-size: 13px; letter-spacing: .12em;}
.st-key-agent_panel .prog {margin-top: 0;}
.st-key-agent_panel .prog .t {margin-bottom: 6px; color: var(--text-muted);}
.st-key-agent_panel .prog .bar {height: 8px; background: var(--surface-2);}
.st-key-agent_panel .prog .bar i {background: linear-gradient(90deg, var(--accent), var(--accent-2));}
.st-key-tindakan, .st-key-indicator_panel {
    min-height: 0;
    padding: 18px;
    border: 1px solid var(--border);
    background: var(--surface-1);
    box-shadow: var(--shadow-card);
}
.st-key-tindakan [data-testid="stWidgetLabel"] {margin-bottom: 10px;}
.st-key-tindakan [data-testid="stWidgetLabel"] p {margin: 0;}
.st-key-tindakan [role="radiogroup"] {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    grid-auto-rows: 1fr;
    gap: 10px !important;
    width: 100% !important;
}
.st-key-tindakan [role="radiogroup"] label,
.st-key-tindakan [role="radio"] {
    box-sizing: border-box;
    display: flex !important;
    align-items: center;
    min-width: 0;
    min-height: 56px;
    height: 100%;
    margin: 0;
    padding: 10px 12px !important;
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    background: var(--surface-2);
    transition: border-color 160ms ease, background 160ms ease, transform 160ms ease;
}
.st-key-tindakan [role="radiogroup"] label:hover,
.st-key-tindakan [role="radio"]:hover {border-color: var(--border-strong); transform: translateY(-1px);}
.st-key-tindakan [role="radiogroup"] label:has(input:checked),
.st-key-tindakan [role="radio"][aria-checked="true"] {
    border-color: var(--accent);
    background: rgba(52,245,160,.08);
}
.st-key-tindakan [role="radiogroup"] p,
.st-key-tindakan [role="radio"] p {
    margin: 0;
    color: var(--text) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 14px !important;
    font-weight: 600;
    line-height: 1.3;
}
.st-key-tindakan input:focus-visible,
.st-key-tindakan [role="radio"]:focus-visible,
.st-key-indicator_grid button:focus-visible,
.st-key-btn_kirim button:focus-visible {
    outline: 2px solid var(--accent-2) !important;
    outline-offset: 2px !important;
}
.st-key-btn_kirim, .st-key-btn_kirim .stButton, .st-key-btn_kirim button {width: 100%;}
.st-key-btn_kirim {margin-top: 16px;}
.st-key-btn_kirim .stButton > button {
    width: 100%;
    min-width: 0;
    min-height: 52px;
    border: 0;
    border-radius: var(--radius-md);
    background: var(--accent) !important;
    box-shadow: 0 4px 14px rgba(52,245,160,.14);
    animation: none !important;
    transition: background 160ms ease, transform 160ms ease, box-shadow 160ms ease;
}
.st-key-btn_kirim .stButton > button::after {display: none;}
.st-key-btn_kirim .stButton > button * {
    color: #062014 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    letter-spacing: .1em !important;
}
.st-key-btn_kirim .stButton > button:hover:not(:disabled) {
    background: #5BFFB4 !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(52,245,160,.2);
}
.st-key-btn_kirim .stButton > button:disabled {opacity: .5; cursor: not-allowed;}
.st-key-indicator_panel .slbl {margin: 0 0 12px;}
.st-key-indicator_grid [data-testid="stHorizontalBlock"] {
    align-items: stretch;
    gap: 10px;
    margin-bottom: 8px;
}
.st-key-indicator_grid [data-testid="column"] {min-width: 0;}
.st-key-indicator_grid [data-testid="stElementContainer"] {height: 100%; margin: 0;}
.st-key-indicator_grid .stButton,
.st-key-indicator_grid .stButton > button {width: 100%; height: 100%;}
.st-key-indicator_grid .stButton > button {
    box-sizing: border-box;
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
    min-height: 56px;
    padding: 9px 11px;
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    background: var(--surface-2) !important;
    box-shadow: none !important;
    animation: none !important;
    justify-content: flex-start;
    text-align: left;
    transition: border-color 160ms ease, background 160ms ease, transform 160ms ease;
}
.st-key-indicator_grid .stButton > button::before {
    content: "";
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 18px;
    width: 18px;
    height: 18px;
    box-sizing: border-box;
    border: 1px solid var(--text-muted);
    border-radius: 4px;
    color: #062014;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 700;
}
.st-key-indicator_grid [class*="st-key-del_"] .stButton > button::before {
    content: "✓";
    border-color: var(--accent);
    background: var(--accent);
}
.st-key-indicator_grid [class*="st-key-del_"] .stButton > button p::first-letter {font-size: 0 !important;}
.st-key-indicator_grid .stButton > button::after {display: none;}
.st-key-indicator_grid .stButton > button p {
    margin: 0;
    white-space: normal;
    text-align: left;
    line-height: 1.3;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    letter-spacing: 0 !important;
    color: var(--text) !important;
    overflow-wrap: anywhere;
}
.st-key-indicator_grid [class*="st-key-pil_"] .stButton > button:hover {
    border-color: var(--border-strong) !important;
    background: #1B2A44 !important;
    transform: translateY(-1px);
}
.st-key-indicator_grid [class*="st-key-del_"] .stButton > button {
    border-color: var(--accent) !important;
    background: rgba(52,245,160,.08) !important;
}
.st-key-indicator_grid [class*="st-key-del_"] .stButton > button p {color: var(--text) !important;}
.st-key-indicator_grid [class*="st-key-del_"] .stButton > button:hover {
    border-color: var(--accent) !important;
    background: rgba(52,245,160,.14) !important;
    transform: translateY(-1px);
}
.sim-err {margin-top: 8px; color: var(--danger);}

/* ===== LAYOUT: kolom kiri lebar (pesan, indikator) | kolom kanan sempit (kartu, tindakan) =====
   Kedua baris pakai lebar kolom sama + align stretch => kartu sejajar pesan, tindakan sejajar indikator */
.st-key-email_top [data-testid="stHorizontalBlock"],
.st-key-email_bottom [data-testid="stHorizontalBlock"] {align-items: stretch !important; gap: 24px;}
.st-key-email_top [data-testid="stColumn"] > [data-testid="stVerticalBlock"],
.st-key-email_bottom [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {height: 100%;}
.st-key-email_top [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"],
.st-key-email_bottom [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] {flex: 1 1 auto; align-self: stretch;}
.st-key-agent_panel [data-testid="stElementContainer"],
.st-key-agent_panel [data-testid="stMarkdown"],
.st-key-agent_panel [data-testid="stMarkdownContainer"],
.st-key-message_panel [data-testid="stElementContainer"],
.st-key-message_panel [data-testid="stMarkdown"],
.st-key-message_panel [data-testid="stMarkdownContainer"] {height: 100%; width: 100%;}
.st-key-agent_panel [data-testid="stMarkdown"] > div,
.st-key-message_panel [data-testid="stMarkdown"] > div {height: 100%;}
.st-key-agent_panel [data-testid="stMarkdownContainer"],
.st-key-message_panel [data-testid="stMarkdownContainer"] {margin-bottom: 0 !important;}
.st-key-message_panel .spanel {height: 100%;}

.st-key-message_panel .spanel {padding: 32px 36px;}
.st-key-message_panel .msg td {font-size: 16px; line-height: 1.7;}
.st-key-agent_panel .idcard {align-items: center; text-align: center; justify-content: center; gap: 12px; padding: 18px;}
.st-key-agent_panel .idrow, .st-key-agent_panel .prog {width: 100%;}
.st-key-tindakan {display: flex; flex-direction: column; justify-content: space-between;}
.st-key-email_bottom .st-key-tindakan [role="radiogroup"] {grid-template-columns: 1fr !important; grid-auto-rows: auto; gap: 8px !important;}
.st-key-email_bottom .st-key-tindakan [role="radiogroup"] label {min-height: 46px;}

@media (max-width: 1023px) {
    body:has(.st-key-email_layout) .block-container {padding-right: 20px !important; padding-left: 20px !important;}
    .st-key-email_layout {gap: 12px;}
    .st-key-email_top [data-testid="stHorizontalBlock"],
    .st-key-email_bottom [data-testid="stHorizontalBlock"] {flex-direction: column !important; gap: 12px;}
    .st-key-email_top [data-testid="column"],
    .st-key-email_bottom [data-testid="column"] {width: 100% !important; flex: 1 1 100% !important;}
    .st-key-message_panel .spanel {height: auto;}
    .st-key-agent_panel .idcard {min-height: 0; padding: 14px 18px;}
    .st-key-indicator_grid [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 10px;
    }
    .st-key-indicator_grid [data-testid="column"] {width: 100% !important; flex: 1 1 auto !important; max-width: none !important;}
}
@media (max-width: 639px) {
    body:has(.st-key-email_layout) .block-container {padding: 8px 16px 20px !important;}
    body:has(.st-key-email_layout) .phisx-header {min-height: 44px; margin-bottom: 7px;}
    body:has(.st-key-email_layout) .phisx-header .logo {font-size: 17px;}
    body:has(.st-key-email_layout) .phisx-header .sub {font-size: 8px; letter-spacing: .04em;}
    body:has(.st-key-email_layout) .phisx-header .kode {font-size: 13px;}
    body:has(.st-key-email_layout) .steps {gap: 5px; margin-bottom: 9px;}
    body:has(.st-key-email_layout) .steps .stp {gap: 4px; font-size: 8px; letter-spacing: .02em;}
    body:has(.st-key-email_layout) .steps .ln {width: 8px;}
    body:has(.st-key-email_layout) .steps .dot {width: 6px; height: 6px;}
    body:has(.st-key-email_layout) .sim-title {font-size: 27px; margin-bottom: 12px;}
    .st-key-email_layout {gap: 10px;}
    .st-key-email_top [data-testid="stHorizontalBlock"],
    .st-key-email_bottom [data-testid="stHorizontalBlock"] {gap: 10px;}
    .st-key-message_panel .spanel {padding: 16px;}
    .st-key-message_panel .msg td {padding: 8px 5px; font-size: 14px; line-height: 1.5;}
    .st-key-message_panel .msg td.k {width: 70px; font-size: 10px;}
    .st-key-message_panel .msg .link {font-size: 11px;}
    .st-key-agent_panel .idcard {gap: 8px;}
    .st-key-tindakan, .st-key-indicator_panel {padding: 15px;}
    .st-key-tindakan [role="radiogroup"] {gap: 8px !important;}
    .st-key-tindakan [role="radiogroup"] label,
    .st-key-tindakan [role="radio"] {min-height: 54px; padding: 9px !important;}
    .st-key-tindakan [role="radiogroup"] p,
    .st-key-tindakan [role="radio"] p {font-size: 13px !important;}
    .st-key-indicator_grid [data-testid="stHorizontalBlock"] {
        display: grid !important;
        grid-template-columns: 1fr !important;
        gap: 8px;
        margin-bottom: 8px;
    }
    .st-key-indicator_grid [data-testid="column"] {width: 100% !important; flex: 1 1 100% !important;}
    .st-key-indicator_grid .stButton > button {min-height: 52px;}
    .st-key-btn_kirim {
        position: sticky;
        bottom: 12px;
        z-index: 5;
        padding: 8px 0 0;
        background: var(--surface-1);
    }
}
@media (prefers-reduced-motion: reduce) {
    body:has(.st-key-email_layout) *,
    body:has(.st-key-email_layout) *::before,
    body:has(.st-key-email_layout) *::after {
        scroll-behavior: auto !important;
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
    }
}
</style>
"""


def kartu_agen(selesai_semua=False):
    """ID card agen tanpa tali, dengan progres simulasi."""
    ss = st.session_state
    n = len(ss.order)
    k = n if selesai_semua else min(ss.idx + 1, n)
    status = "Tugas selesai" if selesai_semua else "Sedang bertugas"
    return (
        f'<div class="hang"><div class="idcard">'
        f'<span class="idtitle">PHISX AGENT</span><div class="avatar">{AVATAR}</div>'
        f'<span class="idname">{html.escape(ss.nama.upper())}</span>'
        f'<span class="idstat ok"><span class="dot hijau"></span>{status}</span>'
        f'<div class="idrow"><span class="l">ID SESI</span><span class="v">{html.escape(ss.sid.upper())}</span></div>'
        f'<div class="prog"><div class="t"><span>PROGRES</span><span>{k} / {n}</span></div>'
        f'<div class="bar"><i style="width:{round(100 * k / n)}%"></i></div></div></div></div>'
    )


def panel_pesan(sc):
    """Pesan simulasi dalam tabel; teks putih neon."""
    e = html.escape
    baris = (
        f'<tr><td class="k">DARI</td><td>{e(sc["from"])}</td></tr>'
        f'<tr><td class="k">SUBJEK</td><td>{e(sc["subject"])}</td></tr>'
        f'<tr><td class="k">ISI</td><td>{e(sc["body"]).replace(chr(10), "<br>")}</td></tr>'
    )
    if sc.get("attachment"):
        baris += f'<tr><td class="k">LAMPIRAN</td><td><span class="att">📎 {e(sc["attachment"])}</span></td></tr>'
    if sc.get("link_text"):
        baris += f'<tr><td class="k">LINK</td><td><span class="link">{e(sc["link_text"])}</span></td></tr>'
    return f'<div class="spanel"><div class="slbl">PESAN SIMULASI</div><table class="msg">{baris}</table></div>'


def kerangka(judul, aktif=2, selesai_semua=False):
    """Header dan isi halaman simulasi memenuhi lebar viewport tanpa kartu ID."""
    header()
    st.markdown(langkah_ke(aktif) + f'<div class="phisx-title glowtitle sim-title">{judul}</div>', unsafe_allow_html=True)
    return st.container()


def panel_indikator(sc, catalog):
    """Panel indikator: pilihan terbaru berada di depan, sisanya tetap urut katalog."""
    ss = st.session_state
    kunci = f"pilih_{sc['id']}"
    ss.setdefault(kunci, [])
    pilih = ss[kunci]

    # Jaga state tetap unik dan valid, tanpa mengubah urutan pemilihan yang sah.
    pilih[:] = list(dict.fromkeys(k for k in pilih if k in catalog))
    tersedia = [k for k in catalog if k not in pilih]
    tampilan = [(k, True) for k in pilih] + [(k, False) for k in tersedia]

    with st.container(key="indicator_panel"):
        st.markdown('<div class="slbl">INDIKATOR PESAN · PILIH SEMUA YANG SESUAI</div>', unsafe_allow_html=True)
        with st.container(key="indicator_grid"):
            for awal in range(0, len(tampilan), 3):
                kolom = st.columns(3, gap="small")
                for area, (k, sudah_dipilih) in zip(kolom, tampilan[awal:awal + 3]):
                    with area:
                        if sudah_dipilih:
                            if st.button(f"✓ {catalog[k]['label']}  ×", key=f"del_{sc['id']}_{k}"):
                                pilih.remove(k)
                                st.rerun()
                        elif st.button(catalog[k]["label"], key=f"pil_{sc['id']}_{k}"):
                            pilih.append(k)
                            st.rerun()
    return pilih


def halaman_simulasi(sc, catalog):
    ss = st.session_state
    layout = kerangka(f"PESAN {ss.idx + 1} DARI {len(ss.order)}")
    with layout:
        with st.container(key="email_layout"):
            # Dua baris, kedua baris memakai lebar kolom yang SAMA supaya sejajar:
            # baris 1 = pesan | kartu agen, baris 2 = indikator | tindakan
            with st.container(key="email_top"):
                pesan_col, agen_col = st.columns([2.6, 1], gap="large")
                with pesan_col:
                    with st.container(key="message_panel"):
                        st.markdown(panel_pesan(sc), unsafe_allow_html=True)
                with agen_col:
                    with st.container(key="agent_panel"):
                        st.markdown(kartu_agen(), unsafe_allow_html=True)

            with st.container(key="email_bottom"):
                indikator_col, aksi_col = st.columns([2.6, 1], gap="large")
                with indikator_col:
                    dipilih = panel_indikator(sc, catalog)
                with aksi_col:
                    with st.container(key="tindakan"):
                        aksi = st.radio(
                            "APA YANG AKAN KAMU LAKUKAN?",
                            options=list(EMAIL_LABELS.keys()),
                            format_func=lambda k: EMAIL_LABELS[k],
                            index=None,
                            key=f"aksi_{sc['id']}",
                        )
                        kirim = st.button("KIRIM JAWABAN", key="btn_kirim")
                    if ss.get("sim_error"):
                        st.markdown('<div class="sim-err">Pilih tindakanmu dulu sebelum mengirim.</div>', unsafe_allow_html=True)

            if kirim:
                if aksi is None:
                    ss.sim_error = True
                    st.rerun()
                ss.sim_error = False
                benar, salah, terlewat, skor_ind = hitung_indikator(sc, catalog, dipilih)
                poin = EMAIL_POINTS[sc["is_phishing"]][aksi]
                write_log(sc["id"], "email", aksi, poin, "BENAR" if poin >= BATAS_BENAR else "SALAH")
                ss.cur = {"benar": sorted(benar), "salah": sorted(salah), "terlewat": sorted(terlewat), "skor_ind": skor_ind}
                if aksi == "klik_link":
                    ss.step = "login"
                    st.rerun()
                else:
                    selesai(sc, poin, aksi)


def halaman_login_palsu(sc):
    ss = st.session_state
    kanan = kerangka(f"PESAN {ss.idx + 1} DARI {len(ss.order)}")
    e = html.escape
    with kanan:
        with st.container(key="login_layout"):
            banner = f'<div class="ban">{e(sc["login_banner"])}</div>' if sc.get("login_banner") else ""
            st.markdown(
                '<div class="warn">Kamu mengklik link di pesan tadi, dan halaman ini terbuka.</div>'
                f'<div class="fake"><div class="url">🔒 {e(sc["login_url"])}</div><div class="isi">'
                f'<h3>{e(sc["login_title"])}</h3>{banner}'
                '<div class="inp">user_dummy</div><div class="inp">••••••••</div><div class="btn">Masuk</div>'
                '<div style="font-size:12px;color:#64748B;margin-top:10px">Simulasi: kolom diisi dummy dan dikunci. Jangan masukkan data asli.</div>'
                '</div></div>',
                unsafe_allow_html=True,
            )
            with st.container(key="tindakan"):
                aksi = st.radio(
                    "APA YANG KAMU LAKUKAN DI HALAMAN INI?",
                    options=list(LOGIN_LABELS.keys()),
                    format_func=lambda k: LOGIN_LABELS[k],
                    index=None,
                    key=f"login_{sc['id']}",
                )
                kirim = st.button("KIRIM TINDAKAN", key="btn_kirim")
            if kirim:
                if aksi is None:
                    ss.sim_error = True
                    st.rerun()
                ss.sim_error = False
                poin = LOGIN_POINTS[sc["is_phishing"]][aksi]
                write_log(sc["id"], "halaman_login", aksi, poin, "BENAR" if poin >= BATAS_BENAR else "SALAH")
                selesai(sc, poin, aksi)
            if ss.get("sim_error"):
                st.markdown('<div class="sim-err">Pilih tindakanmu dulu.</div>', unsafe_allow_html=True)


def label_tindakan(r):
    if r.get("di_login"):
        return "Klik link → " + LOGIN_LABELS[r["tindakan"]]
    return EMAIL_LABELS[r["tindakan"]]


def halaman_umpan_balik(sc, catalog):
    ss = st.session_state
    r = ss.results[-1]
    kanan = kerangka("UMPAN BALIK")
    e = html.escape

    def grup(judul, warna, keys, kelas, tanda):
        isi = "".join(f'<span class="chip {kelas}">{e(catalog[k]["label"])} {tanda}</span>' for k in keys)
        return f'<div class="grp" style="color:{warna}">{judul} ({len(keys)})</div><div class="chips">{isi or "<span class=tidak>Tidak ada</span>"}</div>'

    with kanan:
        with st.container(key="feedback_layout"):
            st.markdown(kartu_agen(), unsafe_allow_html=True)
            jenis = "INI PHISHING" if sc["is_phishing"] else "INI PESAN ASLI"
            warna = "#2EE59D" if r["benar"] else "#F87171"
            st.markdown(
                f'<div class="spanel"><div class="slbl">UMPAN BALIK PESAN {ss.idx + 1}</div>'
                f'<div class="verdict" style="color:{warna}">{"TEPAT!" if r["benar"] else "KURANG TEPAT!"} {jenis}</div>'
                f'<div class="stats"><div><b>TINDAKANMU</b><span style="font-size:14px">{e(label_tindakan(r))}</span></div>'
                f'<div><b>POIN KEPUTUSAN</b><span>{r["poin_keputusan"]}</span></div>'
                f'<div><b>POIN INDIKATOR</b><span>{r["poin_indikator"]}</span></div>'
                f'<div><b>TOTAL</b><span style="color:#2EE59D">{r["total"]}</span></div></div>'
                + grup("✓ BENAR KAMU PILIH", "#34D399", r["benar_ind"], "ok", "✓")
                + grup("✕ SALAH PILIH (TIDAK ADA DI PESAN)", "#F87171", r["salah"], "bad", "✕")
                + grup("! TERLEWAT", "#FBBF24", r["terlewat"], "miss", "!")
                + f'<div class="pj"><b style="color:#F8FAFC">Penjelasan:</b> {e(sc["penjelasan"])}</div></div>',
                unsafe_allow_html=True,
            )
            habis = ss.idx + 1 >= len(ss.order)
            if st.button("LIHAT HASIL AKHIR" if habis else "PESAN BERIKUTNYA", key="btn_lanjut"):
                ss.idx += 1
                ss.step = "end" if habis else "email"
                st.rerun()


def skor_maks(sc, catalog):
    return (5 if sc["is_phishing"] else 3) + sum(catalog[k]["bobot"] for k in sc["indicators"])


def halaman_hasil(skenario, catalog):
    ss = st.session_state
    hasil = ss.results
    n_benar = sum(r["benar"] for r in hasil)
    persen = round(100 * n_benar / len(hasil))
    total = sum(r["total"] for r in hasil)
    per_id = {s["id"]: s for s in skenario}
    maks = sum(skor_maks(per_id[r["id"]], catalog) for r in hasil)
    if persen >= 80:
        kategori, warna = "WASPADA", "#2EE59D"
    elif persen >= 50:
        kategori, warna = "SETENGAH WASPADA", "#FBBF24"
    else:
        kategori, warna = "BERISIKO", "#F87171"
    e = html.escape

    kanan = kerangka("HASIL AKHIR", aktif=3, selesai_semua=True)
    with kanan:
        with st.container(key="results_layout"):
            meter = "".join(f'<i class="{"on" if r["benar"] else "off"}"></i>' for r in hasil)
            baris = "".join(
                f'<tr><td>{r["id"]}</td><td>{e(per_id[r["id"]]["subject"])}</td>'
                f'<td>{"Phishing" if r["jenis"] == "phishing" else "Asli"}</td><td>{e(label_tindakan(r))}</td>'
                f'<td><b style="color:#F8FAFC">{r["total"]}</b> / {skor_maks(per_id[r["id"]], catalog)}</td>'
                f'<td><span class="badge {"b" if r["benar"] else "s"}">{"✓ Benar" if r["benar"] else "✕ Salah"}</span></td></tr>'
                for r in hasil
            )
            # saran latihan dihitung dari jawaban pemain
            hitung = {}
            for r in hasil:
                for k in r["terlewat"]:
                    hitung[k] = hitung.get(k, 0) + 1
            sering = sorted(hitung, key=lambda k: -hitung[k])[:2]
            tips = []
            if any(not r["benar"] and r["jenis"] == "sah" for r in hasil):
                tips.append("Kamu salah menilai <b>pesan asli</b>. Pesan dengan domain resmi yang tidak meminta data biasanya aman dibuka.")
            if any(r.get("di_login") and r["tindakan"] == "masuk" and r["jenis"] == "phishing" for r in hasil):
                tips.append("Kamu menekan <b>Masuk</b> di halaman login palsu. Selalu cek alamat URL sebelum mengisi apa pun.")
            if sering:
                tips.append("Indikator yang paling sering terlewat: " + " dan ".join(f"<b>{e(catalog[k]['label'])}</b>" for k in sering) + ".")
            if not tips:
                tips.append("Kerja bagus! Tetap biasakan mengecek domain dan tidak memberi data lewat link di pesan.")
            st.markdown(
                f'<div class="spanel"><div class="slbl">KATEGORI AKHIR</div>'
                f'<div class="kat" style="color:{warna};filter:drop-shadow(0 0 14px {warna}88)">{kategori}</div>'
                f'<div class="ring">Keputusan tepat <b>{n_benar} dari {len(hasil)}</b> ({persen}%) · Total skor <b>{total} dari {maks}</b></div>'
                f'<div class="meter">{meter}</div><div class="ket">4–5 benar: Waspada · 3 benar: Setengah waspada · 0–2 benar: Berisiko</div></div>'
                f'<div class="spanel"><div class="slbl">RINCIAN PER PESAN</div><div class="table-wrap"><table class="hs">'
                f'<tr><td>SOAL</td><td>PESAN</td><td>JENIS</td><td>TINDAKAN</td><td>TOTAL</td><td>HASIL</td></tr>{baris}</table></div></div>'
                f'<div class="spanel"><div class="slbl">YANG PERLU KAMU LATIH</div><ul class="tips">'
                + "".join(f"<li>{t}</li>" for t in tips) + "</ul></div>",
                unsafe_allow_html=True,
            )
            if st.button("AGEN BERIKUTNYA", key="btn_agen"):
                # kosongkan nama dan ID untuk penguji berikutnya
                for k in list(ss.keys()):
                    del ss[k]
                st.rerun()
            if st.button("ULANGI SIMULASI", key="btn_ulang"):
                # pemain yang sama: nama tetap, ID sesi baru, urutan soal diacak ulang
                nama = ss.nama
                for k in list(ss.keys()):
                    del ss[k]
                init_state(len(skenario))
                ss.nama, ss.nama_ok, ss.step = nama, True, "email"
                st.rerun()


# ---------- program utama ----------
def main():
    st.set_page_config(page_title="PhisX - Phishing Detective", page_icon="aset/logo-phishing.png", layout="wide")
    data = load_data()
    catalog = data["indikator"]
    skenario = data["skenario"]
    init_state(len(skenario))
    cek_sesi_habis(len(skenario))
    for k, v in {"nama": "", "nama_ok": False, "nama_error": False, "nav": 0, "err_n": 0, "sim_error": False}.items():
        st.session_state.setdefault(k, v)
    if st.session_state.pop("sesi_habis", False):
        st.toast(f"Sesi berakhir karena tidak ada aktivitas lebih dari {BATAS_DIAM_MENIT} menit. Silakan mulai lagi.", icon="⏱️")
    if st.session_state.pop("log_gagal", False):
        st.toast("Hasil belum bisa dicatat ke berkas log, tetapi simulasi tetap bisa dilanjutkan.", icon="⚠️")

    step = st.session_state.step
    if step in ("home", "nama"):
        # tampilan baru (tema PhisX) hanya untuk beranda dan halaman nama
        st.markdown(CSS_TEMA + CSS_ANIMASI + CSS_UTAMA + CSS_NAMA, unsafe_allow_html=True)
        if step == "home":
            halaman_utama()
        else:
            halaman_nama()
        return

    # langkah kerja, simulasi, login palsu, umpan balik, hasil: tema baru tanpa animasi masuk
    if step in ("langkah", "intro"):
        st.markdown(CSS_TEMA + CSS_SIM + CSS_LANGKAH + CSS_ANIMASI, unsafe_allow_html=True)
        halaman_langkahkerja(skenario[st.session_state.order[0]])
        return
    email_css = CSS_EMAIL if step == "email" else ""
    st.markdown(CSS_TEMA + CSS_ANIMASI + CSS_SIM + email_css, unsafe_allow_html=True)
    if step == "end":
        halaman_hasil(skenario, catalog)
    else:
        sc = skenario[st.session_state.order[st.session_state.idx]]
        if step == "email":
            halaman_simulasi(sc, catalog)
        elif step == "login":
            halaman_login_palsu(sc)
        elif step == "feedback":
            halaman_umpan_balik(sc, catalog)

main()
