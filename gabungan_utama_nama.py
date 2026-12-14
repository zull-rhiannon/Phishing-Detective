"""PhisX - gabungan halaman utama + halaman nama.

Jalankan:  streamlit run gabungan_utama_nama.py
Alur: beranda --START--> nama --MASUK (nama valid)--> "Berhasil masuk" (ID card terisi)
Halaman langkah kerja dan simulasi belum digabung di file ini.
Versi ini tanpa animasi perpindahan halaman (versi dengan animasi: gabungan_utama_nama_v1.py).
"""
import html
import uuid

import streamlit as st

st.set_page_config(page_title="PhisX - Phishing Detective", page_icon="🎣", layout="wide")

for k, v in {"page": "home", "nama_page": "form", "nama_error": False, "nama": "", "sid": "",
             "nav": 0, "err_n": 0}.items():
    st.session_state.setdefault(k, v)


# =====================================================================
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
    """Ganti halaman (tanpa animasi perpindahan)."""
    st.session_state.page = tujuan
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
        f'<div class="hang">{HOOK}<div class="idcard"><div class="scan" aria-hidden="true"></div>'
        f'<span class="idtitle">PHISX AGENT</span><div class="avatar">{AVATAR}</div>'
        f'<span class="idname">{nama_tampil}</span>{status}'
        f'<div class="idrow"><span class="l">ID SESI</span>{id_html}</div>'
    )


# =====================================================================
# HALAMAN UTAMA
# =====================================================================
# CSS khusus halaman ini (dipasang sekali oleh app.py bersama tema dan animasi)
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
# CSS khusus halaman ini (dipasang sekali oleh app.py bersama tema dan animasi)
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
        st.markdown(kartu_id(ss.nama, ss.sid), unsafe_allow_html=True)

    with kanan:
        if ss.nama_page == "ok":
            with st.container(key=f"kartu_nama_{ss.nav}"):
                nama = html.escape(ss.nama)
                st.markdown(
                    f'<div class="lbl">BERHASIL MASUK</div><div class="oktxt">Selamat datang, <span class="hl">{nama}</span>. '
                    'ID sesimu sudah terisi di kartu. Halaman langkah kerja menyusul.</div>',
                    unsafe_allow_html=True,
                )
                if st.button("MASUK ULANG", key="btn_masuk"):
                    ss.update(nama_page="form", nama="", sid="", nama_error=False)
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
                    ss.sid = uuid.uuid4().hex[:6]  # ID acak, baru dibuat setelah nama valid
                    ss.nama_error = False
                    ss.nama_page = "ok"  # sementara: tampilkan "Berhasil masuk" (langkah kerja belum digabung)
                st.rerun()
            if st.button("← Kembali", key="btn_kembali"):
                pindah_halaman("home")
                ss.nama_error = False
                st.rerun()


# =====================================================================
# PROGRAM UTAMA
# =====================================================================
# semua CSS dipasang dalam satu blok supaya tidak menambah jarak kosong di atas halaman
st.markdown(CSS_TEMA + CSS_ANIMASI + CSS_UTAMA + CSS_NAMA, unsafe_allow_html=True)

HALAMAN = {"home": halaman_utama, "nama": halaman_nama}
HALAMAN[st.session_state.page]()
