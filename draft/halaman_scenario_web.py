"""Draft halaman langkah kerja PhisX (file terpisah, bisa dijalankan sendiri).

Jalankan:  streamlit run draft/halaman_langkahkerja.py
Isinya sama dengan pop-up langkah kerja di app.py: pesan pertama tampil diblur,
di atasnya pop-up LANGKAH KERJA, dan tombol MULAI SIMULASI baru aktif setelah dicentang.
Tanpa animasi. Di app.py tombol itu lanjut ke halaman email.
"""
import html
import json
from pathlib import Path

import streamlit as st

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



def cari_data():
    """Cari data/scenarios.json di folder ini atau di folder induknya (untuk file di dalam draft/)."""
    for folder in (Path(__file__).parent, Path(__file__).parent.parent):
        f = folder / "data" / "scenarios.json"
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))["skenario"]
    # cadangan kalau data tidak ditemukan
    return [{"from": "promo@contoh.example", "subject": "Contoh pesan", "body": "Isi pesan contoh.", "link_text": "https://contoh.example"}]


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


# ---------- jalankan halaman ini sendiri ----------
def main():
    st.set_page_config(page_title="PhisX - Langkah Kerja", page_icon="🎣", layout="wide")
    skenario = cari_data()
    ss = st.session_state
    ss.setdefault("step", "langkah")
    ss.setdefault("nama", "Agen Uji")
    ss.setdefault("order", list(range(len(skenario))))
    st.markdown(CSS_TEMA + CSS_LANGKAH, unsafe_allow_html=True)
    if ss.step == "langkah":
        halaman_langkahkerja(skenario[ss.order[0]])
    else:
        st.success("MULAI SIMULASI ditekan. Di app.py pemain lanjut ke halaman email.")
        if st.button("Ulangi pop-up"):
            ss.step = "langkah"
            ss.pop("cek_setuju", None)
            st.rerun()


main()
