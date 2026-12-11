import streamlit as st

st.set_page_config(page_title="PhisX - Phishing Detective", page_icon="🎣", layout="wide")

if "page" not in st.session_state:
    st.session_state.page = "home"

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Pixelify+Sans:wght@500;600&display=swap');

#MainMenu, footer, header {visibility: hidden;}
.stApp {
    background-color: #0F1A2B;
    background-image: linear-gradient(#16263E 1px, transparent 1px), linear-gradient(90deg, #16263E 1px, transparent 1px);
    background-size: 48px 48px;
}
.block-container {max-width: 1360px; padding: 0 4rem 3rem 4rem !important;}

.phisx-header {
    display: flex; justify-content: space-between; align-items: center;
    padding: 24px 0; border-bottom: 1px solid #1E3350; margin-bottom: 56px;
    font-family: 'Press Start 2P', monospace;
}
.phisx-header .logo {font-size: 20px; color: #34D399;}
.phisx-header .sub {font-size: 13px; color: #E6F1FF;}

.phisx-title {
    font-family: 'Press Start 2P', monospace; font-size: clamp(22px, 2.6vw, 38px); line-height: 1.5;
    color: #34D399; margin-bottom: 28px;
}
.phisx-text {
    font-family: 'Pixelify Sans', monospace; font-size: 26px; line-height: 1.4; color: #E6F1FF;
    max-width: 520px; margin-bottom: 28px;
}
.phisx-note {font-family: 'Pixelify Sans', monospace; font-size: 18px; color: #9DB4D3; margin-top: 20px;}

.phisx-panel {background: #14233A; border: 1px solid #28405F; border-radius: 24px; overflow: hidden;}
.phisx-panel .bar {height: 44px; padding: 0 20px; display: flex; align-items: center; gap: 8px; background: #0A1322; border-bottom: 1px solid #1E3350;}
.phisx-panel .bar span {width: 11px; height: 11px; border-radius: 50%;}
.phisx-panel .body {padding: 8px 24px; display: flex; justify-content: center;}
.phisx-panel svg {width: 100%; max-width: 1180px; height: auto;}

.phisx-card {padding: 28px; border: 1px solid #28405F; border-radius: 16px; background: #12223A; height: 100%;}
.phisx-card .n {font-family: 'Press Start 2P', monospace; font-size: 14px; color: #34D399;}
.phisx-card .t {font-family: 'Pixelify Sans', monospace; font-size: 22px; font-weight: 600; color: #E6F1FF; margin: 12px 0;}
.phisx-card .d {font-family: 'Pixelify Sans', monospace; font-size: 18px; line-height: 1.4; color: #9DB4D3;}

div.stButton > button {
    font-family: 'Press Start 2P', monospace; font-size: 20px;
    min-width: 240px; min-height: 64px; padding: 0 40px;
    color: #0F1A2B; background: #34D399;
    border: none; border-radius: 999px; box-shadow: 0 6px 0 #0E8F63;
    animation: pulse 1.8s ease-in-out infinite;
}
div.stButton > button:hover {background: #4ADE9F; color: #0F1A2B;}
div.stButton > button:active {transform: translateY(4px); box-shadow: 0 1px 0 #0E8F63;}

.sway{animation:sway 4s ease-in-out infinite}
.s2{animation-delay:-1.3s}
.s3{animation-delay:-2.6s;animation-duration:5s}
@keyframes sway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
.bob{animation:bob 3s ease-in-out infinite}
.float{animation:bob 3.6s ease-in-out infinite;animation-delay:-1s}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.blink{animation:blink 1.6s ease-in-out infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}
.pulse{animation:pulse 1.8s ease-in-out infinite}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}
.cursor{animation:cur 1s steps(1) infinite}
@keyframes cur{50%{opacity:0}}
@media (prefers-reduced-motion: reduce){*{animation:none !important}}
/* tata letak tengah */
.phisx-title {text-align: center; margin-bottom: 32px;}
.phisx-text {text-align: center; margin: 32px auto 28px auto; max-width: 620px;}
.phisx-note {text-align: center;}
div.stButton {display: flex; justify-content: center;}
</style>
""",
    unsafe_allow_html=True,
)

ILLUSTRATION = """
<svg role="img" aria-label="Ilustrasi umpan phishing" viewBox="0 0 560 220">
<rect width="560" height="220" fill="#14233A"/>
<g class="sway s1" style="transform-origin:70px 0px">
<g stroke="#E6F1FF" stroke-width="2.5" fill="none"><path d="M70 0V88"/><path d="M70 88q0 14 -11 12"/></g>
<g transform="rotate(-25 70 130)"><rect x="15" y="108" width="110" height="44" rx="8" fill="#7C5CFF" stroke="#0A1322" stroke-width="2.5"/>
<text x="70" y="138" text-anchor="middle" font-family="monospace" font-size="24" font-weight="700" fill="#E6F1FF">* * * *</text></g>
</g>
<g class="sway s2" style="transform-origin:205px 0px">
<g stroke="#E6F1FF" stroke-width="2.5" fill="none"><path d="M205 0V62"/><path d="M205 62q0 14 -11 12"/></g>
<rect x="150" y="74" width="110" height="78" rx="8" fill="#E6F1FF" stroke="#0A1322" stroke-width="2.5"/>
<circle cx="180" cy="102" r="11" fill="#FF4D6D"/><path d="M164 134q16 -22 32 0z" fill="#FF4D6D"/>
<rect x="206" y="94" width="42" height="6" rx="3" fill="#0F1A2B"/><rect x="206" y="108" width="42" height="6" rx="3" fill="#7C5CFF"/><rect x="206" y="122" width="30" height="6" rx="3" fill="#7C5CFF"/>
</g>
<g class="sway s3" style="transform-origin:480px 0px">
<g stroke="#E6F1FF" stroke-width="2.5" fill="none"><path d="M480 0V84"/><path d="M480 84q0 14 -11 12"/></g>
<g transform="rotate(12 480 130)"><rect x="425" y="96" width="110" height="68" rx="8" fill="#4CC9F0" stroke="#0A1322" stroke-width="2.5"/>
<rect x="425" y="112" width="110" height="14" fill="#0A1322"/><rect x="438" y="140" width="40" height="8" rx="3" fill="#0F1A2B"/><rect x="496" y="136" width="24" height="16" rx="3" fill="#FFD23F"/></g>
</g>
<g class="bob">
<polygon points="392,60 424,38 424,82" fill="#10B981" stroke="#0A1322" stroke-width="2.5" stroke-linejoin="round"/>
<ellipse cx="340" cy="60" rx="54" ry="25" fill="#34D399" stroke="#0A1322" stroke-width="2.5"/>
<path d="M330 36q10 -14 26 -12 -2 10 -8 14z" fill="#10B981" stroke="#0A1322" stroke-width="2.5" stroke-linejoin="round"/>
<circle cx="306" cy="54" r="4.5" fill="#0A1322"/><path d="M296 70q8 6 14 0" stroke="#0A1322" stroke-width="2.5" fill="none"/>
</g>
<g class="float">
<rect x="302" y="128" width="92" height="62" rx="8" fill="#E6F1FF" stroke="#0A1322" stroke-width="2.5"/>
<path d="M302 134l46 32 46 -32" stroke="#0A1322" stroke-width="2.5" fill="none"/>
<circle cx="378" cy="180" r="14" fill="#FF4D6D" stroke="#0A1322" stroke-width="2.5"/>
<text x="378" y="186" text-anchor="middle" font-family="monospace" font-size="17" font-weight="700" fill="#0F1A2B">@</text>
</g>
<g class="blink">
<polygon points="232,170 256,210 208,210" fill="#FFD23F" stroke="#0A1322" stroke-width="2.5" stroke-linejoin="round"/>
<rect x="230" y="181" width="4" height="14" rx="2" fill="#0A1322"/><circle cx="232" cy="202" r="2.5" fill="#0A1322"/>
</g>
<g class="float"><text x="150" y="52" font-family="monospace" font-size="30" font-weight="700" fill="#4CC9F0">$</text></g>
<g class="bob"><text x="505" y="66" font-family="monospace" font-size="30" font-weight="700" fill="#4CC9F0">€</text></g>
<g class="bob"><ellipse cx="258" cy="26" rx="14" ry="5.5" fill="#4CC9F0"/><polygon points="271,26 282,20 282,32" fill="#7C5CFF"/><circle cx="249" cy="25" r="1.5" fill="#0A1322"/></g>
<g class="blink"><circle cx="120" cy="190" r="12" fill="#FF4D6D" stroke="#0A1322" stroke-width="2.5"/><path d="M114 184l12 12M126 184l-12 12" stroke="#0F1A2B" stroke-width="3" stroke-linecap="round"/></g>
<circle cx="40" cy="195" r="6" fill="none" stroke="#FFD23F" stroke-width="2"/><circle cx="455" cy="200" r="5" fill="none" stroke="#FFD23F" stroke-width="2"/>
</svg>
"""


def home():
    st.markdown(
        '<div class="phisx-header"><span class="logo">PHISX</span>'
        '<span class="sub">PHISHING DETECTIVE</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="phisx-title">SELAMAT DATANG DI PHISX!<span class="cursor">_</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="phisx-panel"><div class="body">{ILLUSTRATION}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="phisx-text">Yuk, uji seberapa tajam instingmu saat menemukan sebuah link!</div>',
        unsafe_allow_html=True,
    )
    if st.button("START"):
        st.session_state.page = "quiz"
        st.rerun()
    st.markdown('<div class="phisx-note">Soal singkat, hasil langsung</div>', unsafe_allow_html=True)


def quiz():
    st.markdown('<div class="phisx-title" style="margin-top:56px">SOAL PERTAMA</div>', unsafe_allow_html=True)
    st.markdown('<div class="phisx-text">Isi halaman soal di sini.</div>', unsafe_allow_html=True)
    if st.button("KEMBALI"):
        st.session_state.page = "home"
        st.rerun()


{"home": home, "quiz": quiz}[st.session_state.page]()
