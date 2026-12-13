import streamlit as st

st.set_page_config(page_title="PhisX - Phishing Detective", page_icon="🎣", layout="wide")

if "page" not in st.session_state:
    st.session_state.page = "home"

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;800;900&family=Rajdhani:wght@500;600;700&display=swap');

#MainMenu, footer, header, [data-testid="stHeader"], [data-testid="stToolbar"] {display: none !important;}

/* latar: hijau menyala di atas + kotak-kotak yang bergerak ke samping */
.stApp {
    background-color: #0B1424;
    background-image: radial-gradient(ellipse at 50% 0%, rgba(52,211,153,0.16), transparent 60%);
}
.stApp::before {
    content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background-image:linear-gradient(rgba(52,211,153,.13) 1px,transparent 1px),linear-gradient(90deg,rgba(52,211,153,.13) 1px,transparent 1px);background-size:56px 56px;animation:gridmove 6s linear infinite;-webkit-mask-image:radial-gradient(ellipse at 50% 40%,#000 25%,transparent 78%);mask-image:radial-gradient(ellipse at 50% 40%,#000 25%,transparent 78%);
}
[data-testid="stAppViewContainer"] {position: relative; z-index: 1; background: transparent;}
.block-container {max-width: 1100px; padding: 0 3rem 3rem 3rem !important;}

.phisx-header {
    display: flex; justify-content: space-between; align-items: center;
    padding: 22px 0; margin-bottom: 36px;
    border-bottom: 1px solid rgba(52,211,153,0.2);
}
.phisx-header .logo {font-family: 'Orbitron', sans-serif; font-weight: 900; font-size: 22px; letter-spacing: .08em; color: #34D399;}
.phisx-header .sub {font-family: 'Orbitron', sans-serif; font-weight: 700; font-size: 13px; letter-spacing: .2em; color: #9DB4D3;}

.phisx-title {font-size: clamp(24px, 3.4vw, 44px); text-align: center; margin-bottom: 28px;}

.phisx-panel {
    max-width: 760px; margin: 0 auto; background: rgba(20,35,58,0.85);
    border: 1px solid rgba(52,211,153,0.28); border-radius: 24px;
    box-shadow: 0 0 48px rgba(52,211,153,0.12);
}
.phisx-panel .body {padding: 12px 20px; display: flex; justify-content: center;}
.phisx-panel svg {width: 100%; height: auto;}

.phisx-text {
    font-family: 'Rajdhani', sans-serif; font-weight: 600; font-size: 28px; line-height: 1.35;
    color: #D6E6F7; text-align: center; max-width: 620px; margin: 28px auto 28px auto;
}
.phisx-note {font-family: 'Rajdhani', sans-serif; font-weight: 500; font-size: 19px; color: #9DB4D3; text-align: center; margin-top: 18px;}

/* tombol START */
[data-testid="stElementContainer"]:has(.stButton) {width: 100% !important; display: flex; justify-content: center;}
.stButton {display: flex; justify-content: center;}
.stButton > button {
    min-width: 260px; min-height: 64px; padding: 0 44px;
    background: #34D399; border: none; border-radius: 14px;
    position: relative; overflow: hidden; animation: btnglow 2.4s ease-in-out infinite;
}
.stButton > button * {
    font-family: 'Orbitron', sans-serif !important; font-weight: 800 !important;
    font-size: 20px !important; letter-spacing: .2em; color: #062B1D !important; margin: 0;
}
.stButton > button:hover, .stButton > button:focus:not(:active) {background: #4ADEA8; border: none; color: #062B1D;}
.stButton > button:active {transform: translateY(3px); background: #2FC48D;}
.stButton > button::after {
    content: ""; position: absolute; top: 0; left: -60%; width: 36%; height: 100%; pointer-events: none;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.7), transparent);
    transform: skewX(-20deg); animation: shine 2.8s ease-in-out infinite;
}

/* animasi dan efek cahaya */
.sway{animation:sway 4s ease-in-out infinite}
.s1{transform-origin:70px 0px}
.s2{transform-origin:205px 0px;animation-delay:-1.3s}
.s3{transform-origin:480px 0px;animation-delay:-2.6s;animation-duration:5s}
@keyframes sway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
.bob{animation:bob 3s ease-in-out infinite}
.float{animation:bob 3.6s ease-in-out infinite;animation-delay:-1s}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.blink{animation:blink 1.6s ease-in-out infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}
.fishglow{filter:drop-shadow(0 0 10px rgba(52,211,153,.85))}
.halo{transform-origin:340px 62px;animation:halo 3s ease-in-out infinite}
@keyframes halo{0%,100%{opacity:.55;transform:scale(.94)}50%{opacity:1;transform:scale(1.08)}}
.cursor{animation:cur 1s steps(1) infinite}
@keyframes cur{50%{opacity:0}}
.glowtitle{font-family:'Orbitron',sans-serif;font-weight:800;letter-spacing:.06em;line-height:1.3;background-image:linear-gradient(100deg,#34D399 0%,#34D399 32%,#F2FFF9 50%,#34D399 68%,#34D399 100%);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;animation:textshine 4s ease-in-out infinite,titleglow 3s ease-in-out infinite}
@keyframes textshine{0%{background-position:0% 0}60%,100%{background-position:100% 0}}
@keyframes titleglow{0%,100%{filter:drop-shadow(0 0 8px rgba(52,211,153,.4))}50%{filter:drop-shadow(0 0 22px rgba(52,211,153,.85))}}
.neon{text-shadow:0 0 10px rgba(52,211,153,.9),0 0 24px rgba(52,211,153,.5);animation:flicker 5s linear infinite}
@keyframes flicker{0%,18%,22%,25%,53%,57%,100%{opacity:1}20%,24%,55%{opacity:.55}}
.hl{color:#34D399;text-shadow:0 0 14px rgba(52,211,153,.65)}
.phisx-panel{position:relative;overflow:hidden}
.phisx-panel::after{content:"";position:absolute;top:0;left:-40%;width:28%;height:100%;pointer-events:none;background:linear-gradient(100deg,transparent,rgba(190,255,230,.13),transparent);transform:skewX(-18deg);animation:sweep 5.5s ease-in-out infinite}
@keyframes sweep{0%{left:-40%}60%,100%{left:130%}}
.startbtn{position:relative;overflow:hidden;animation:btnglow 2.4s ease-in-out infinite}
.startbtn::after{content:"";position:absolute;top:0;left:-60%;width:36%;height:100%;pointer-events:none;background:linear-gradient(100deg,transparent,rgba(255,255,255,.7),transparent);transform:skewX(-20deg);animation:shine 2.8s ease-in-out infinite}
@keyframes shine{0%{left:-60%}55%,100%{left:130%}}
@keyframes btnglow{0%,100%{box-shadow:0 0 16px rgba(52,211,153,.35),0 5px 0 #0E8F63}50%{box-shadow:0 0 36px rgba(52,211,153,.8),0 5px 0 #0E8F63}}
@keyframes gridmove{from{background-position:0 0,0 0}to{background-position:56px 0,56px 0}}
.phisx-panel {position: relative; overflow: hidden;}
</style>
""",
    unsafe_allow_html=True,
)

ILLUSTRATION = """
<svg role="img" aria-label="Ilustrasi umpan phishing" viewBox="0 0 560 220">
<defs><radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#34D399" stop-opacity=".5"/><stop offset="100%" stop-color="#34D399" stop-opacity="0"/></radialGradient></defs>
<circle class="halo" cx="340" cy="62" r="115" fill="url(#halo)"/>
<g class="sway s1">
<g stroke="#E6F1FF" stroke-width="2.5" fill="none"><path d="M70 0V88"/><path d="M70 88q0 14 -11 12"/></g>
<g transform="rotate(-25 70 130)"><rect x="15" y="108" width="110" height="44" rx="8" fill="#7C5CFF" stroke="#0A1322" stroke-width="2.5"/>
<text x="70" y="138" text-anchor="middle" font-family="monospace" font-size="24" font-weight="700" fill="#E6F1FF">* * * *</text></g>
</g>
<g class="sway s2">
<g stroke="#E6F1FF" stroke-width="2.5" fill="none"><path d="M205 0V62"/><path d="M205 62q0 14 -11 12"/></g>
<rect x="150" y="74" width="110" height="78" rx="8" fill="#E6F1FF" stroke="#0A1322" stroke-width="2.5"/>
<circle cx="180" cy="102" r="11" fill="#FF4D6D"/><path d="M164 134q16 -22 32 0z" fill="#FF4D6D"/>
<rect x="206" y="94" width="42" height="6" rx="3" fill="#0F1A2B"/><rect x="206" y="108" width="42" height="6" rx="3" fill="#7C5CFF"/><rect x="206" y="122" width="30" height="6" rx="3" fill="#7C5CFF"/>
</g>
<g class="sway s3">
<g stroke="#E6F1FF" stroke-width="2.5" fill="none"><path d="M480 0V84"/><path d="M480 84q0 14 -11 12"/></g>
<g transform="rotate(12 480 130)"><rect x="425" y="96" width="110" height="68" rx="8" fill="#4CC9F0" stroke="#0A1322" stroke-width="2.5"/>
<rect x="425" y="112" width="110" height="14" fill="#0A1322"/><rect x="438" y="140" width="40" height="8" rx="3" fill="#0F1A2B"/><rect x="496" y="136" width="24" height="16" rx="3" fill="#FFD23F"/></g>
</g>
<g class="bob fishglow">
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
        '<div class="phisx-header"><span class="logo neon">PHISX</span>'
        '<span class="sub">PHISHING DETECTIVE</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="phisx-title glowtitle">SELAMAT DATANG DI PHISX!<span class="cursor">_</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="phisx-panel"><div class="body">{ILLUSTRATION}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="phisx-text">Yuk, uji seberapa tajam instingmu saat menemukan '
        '<span class="hl">sebuah link!</span></div>',
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        if st.button("START"):
            st.session_state.page = "quiz"
            st.rerun()
    st.markdown('<div class="phisx-note">Soal singkat, hasil langsung</div>', unsafe_allow_html=True)


def quiz():
    st.markdown('<div class="phisx-title glowtitle" style="margin-top:56px">SOAL PERTAMA</div>', unsafe_allow_html=True)
    st.markdown('<div class="phisx-text">Isi halaman soal di sini.</div>', unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        if st.button("KEMBALI"):
            st.session_state.page = "home"
            st.rerun()


{"home": home, "quiz": quiz}[st.session_state.page]()
