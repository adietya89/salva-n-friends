
from pathlib import Path
import textwrap
import os
import re
from datetime import date, timedelta

import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import streamlit as st
import pandas as pd
import yfinance as yf
import altair as alt
import auth  # Modul autentikasi: auth.py


ROOT_DIR = Path(__file__).resolve().parent
TICKER_FILE = ROOT_DIR / "idx_tickers.csv"
LOGO_FILE = ROOT_DIR / "logo.png"

MENU_ITEMS = [
    "Home",
    "Dashboard",
    "Kalkulator Saham",
    "Market Movers",
    "Program Kami",
    "Tim Mentor",
    "Tentang Kami",
]


def render_html(html):
    html = textwrap.dedent(str(html)).strip()

    if html:
        st.html(html)


def load_design():
    st.markdown("""
    <style>
    .stApp {
        background:
            radial-gradient(
                ellipse at top,
                #142447 0%,
                #080d1c 45%,
                #050914 100%
            );
        color: #ffffff;
    }

    section[data-testid="stSidebar"] {
        background: #080f20;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        padding-left: 3rem;
        padding-right: 3rem;
        max-width: 100%;
        width: 100%;
    }

    h1, h2, h3, h4, p, label {
        color: #f5f7ff;
    }

    .galaxy-stars {
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }

    .galaxy-stars i {
        position: absolute;
        width: 2px;
        height: 2px;
        background: #ffffff;
        border-radius: 50%;
        opacity: 0.3;
        animation: twinkle 3s infinite ease-in-out;
    }

    @keyframes twinkle {
        0%, 100% {
            opacity: 0.15;
            transform: scale(0.8);
        }
        50% {
            opacity: 0.95;
            transform: scale(1.7);
        }
    }

    .shooting-stars {
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
    }

    .shooting-stars span {
        position: absolute;
        top: -10%;
        left: 0;
        width: 140px;
        height: 2px;
        background: linear-gradient(
            90deg,
            transparent,
            #ffffff,
            #39e6ff,
            transparent
        );
        border-radius: 50%;
        opacity: 0;
        transform: rotate(35deg);
        animation: shooting 7s linear infinite;
    }

    .shooting-stars span:nth-child(1) {
        top: 10%;
        left: 15%;
        animation-delay: 0s;
    }

    .shooting-stars span:nth-child(2) {
        top: 25%;
        left: 55%;
        animation-delay: 3s;
    }

    .shooting-stars span:nth-child(3) {
        top: 5%;
        left: 80%;
        animation-delay: 5s;
    }

    @keyframes shooting {
        0% {
            opacity: 0;
            transform: translate(0, 0) rotate(35deg);
        }
        5% {
            opacity: 1;
        }
        25% {
            opacity: 0;
            transform: translate(450px, 450px) rotate(35deg);
        }
        100% {
            opacity: 0;
            transform: translate(450px, 450px) rotate(35deg);
        }
    }

    /* =====================================================
       ANIMASI TATA SURYA SALVA N FRIENDS
       ===================================================== */
    .space-animation {
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }

    /* Pastikan isi aplikasi tetap berada di atas animasi */
    .block-container {
        position: relative;
        z-index: 2;
    }

    .space-sun {
        position: absolute;
        top: 13%;
        right: 10%;
        width: 76px;
        height: 76px;
        border-radius: 50%;
        background: radial-gradient(circle at 32% 30%, #fffbd0 0%, #ffe36b 24%, #ffad24 62%, #ef5b16 100%);
        box-shadow: 0 0 18px 7px rgba(255,190,55,.45), 0 0 55px 22px rgba(255,139,20,.22), 0 0 100px rgba(255,111,0,.12);
        animation: sunPulse 5s ease-in-out infinite;
    }
    .space-sun::after {
        content: "";
        position: absolute;
        inset: -9px;
        border: 1px solid rgba(255,205,95,.25);
        border-radius: 50%;
        box-shadow: 0 0 20px rgba(255,180,45,.18);
    }

    .space-moon {
        position: absolute;
        top: 39%;
        left: 8%;
        width: 43px;
        height: 43px;
        border-radius: 50%;
        background:
            radial-gradient(circle at 28% 30%, rgba(105,119,143,.45) 0 5%, transparent 6%),
            radial-gradient(circle at 68% 62%, rgba(105,119,143,.35) 0 8%, transparent 9%),
            radial-gradient(circle at 40% 75%, rgba(105,119,143,.28) 0 5%, transparent 6%),
            radial-gradient(circle at 35% 30%, #fff 0%, #dce7f7 48%, #899bb8 100%);
        box-shadow: 0 0 24px rgba(210,230,255,.48), inset -7px -5px 12px rgba(20,35,60,.25);
        animation: moonFloat 9s ease-in-out infinite;
    }

    .space-planet {
        position: absolute;
        border-radius: 50%;
        box-shadow: inset -7px -7px 12px rgba(0,0,0,.42), 0 0 16px rgba(90,190,255,.2);
        animation: planetDrift 8s ease-in-out infinite;
        will-change: transform;
    }
    .planet-one { width: 13px; height: 13px; top: 23%; left: 23%; background: radial-gradient(circle at 30% 28%, #d7d1c5, #8d887f 72%); animation-delay: -.8s; }
    .planet-two { width: 20px; height: 20px; top: 67%; left: 29%; background: radial-gradient(circle at 30% 28%, #ffe0a3, #c87938 72%); animation-delay: -2.4s; }
    .planet-three { width: 25px; height: 25px; top: 54%; right: 31%; background: radial-gradient(circle at 30% 28%, #8ee8ff, #2379c7 70%, #17416d); animation-delay: -1.4s; }
    .planet-four { width: 18px; height: 18px; top: 78%; left: 15%; background: radial-gradient(circle at 30% 28%, #ffb18e, #c54d36 72%); animation-delay: -3.2s; }
    .planet-five { width: 55px; height: 55px; top: 27%; right: 24%; background: radial-gradient(circle at 30% 28%, #ffe6b5, #d99a58 58%, #9b5b34 100%); animation-delay: -2s; }
    .planet-six { width: 43px; height: 43px; top: 73%; right: 13%; background: radial-gradient(circle at 30% 28%, #ffe0a0, #d89b4f 68%, #9a613b); animation-delay: -4s; }
    .planet-seven { width: 31px; height: 31px; top: 17%; left: 48%; background: radial-gradient(circle at 30% 28%, #d8ffff, #70cbd0 65%, #397c91); animation-delay: -2.8s; }
    .planet-eight { width: 29px; height: 29px; top: 83%; right: 39%; background: radial-gradient(circle at 30% 28%, #9bbaff, #4169c5 68%, #263d82); animation-delay: -1.8s; }
    .planet-nine { width: 11px; height: 11px; top: 44%; left: 58%; background: radial-gradient(circle at 30% 28%, #d8d5ff, #7770b8 72%); animation-delay: -3.8s; }

    .planet-ring {
        position: absolute;
        width: 1.75em;
        height: .48em;
        border: 2px solid rgba(255,220,155,.82);
        border-left-color: rgba(255,220,155,.35);
        border-right-color: rgba(255,220,155,.35);
        border-radius: 50%;
        top: 35%;
        left: -38%;
        transform: rotate(-18deg);
        box-shadow: 0 0 7px rgba(255,210,140,.2);
    }
    .planet-four::after {
        content: "";
        position: absolute;
        width: 5px;
        height: 5px;
        border-radius: 50%;
        background: rgba(75,25,25,.35);
        top: 35%;
        left: 58%;
    }
    .planet-five::after {
        content: "";
        position: absolute;
        inset: 20% -12%;
        border: 2px solid rgba(255,218,165,.62);
        border-radius: 50%;
        transform: rotate(-17deg);
    }
    .planet-six::after {
        content: "";
        position: absolute;
        inset: 23% -19%;
        border: 2px solid rgba(170,225,255,.65);
        border-radius: 50%;
        transform: rotate(20deg);
    }

    @keyframes sunPulse {
        0%, 100% { transform: scale(1); filter: brightness(1); }
        50% { transform: scale(1.09); filter: brightness(1.12); }
    }
    @keyframes moonFloat {
        0%, 100% { transform: translate3d(0,0,0) rotate(0deg); }
        50% { transform: translate3d(8px,-20px,0) rotate(12deg); }
    }
    @keyframes planetDrift {
        0%, 100% { transform: translate3d(0,0,0) rotate(0deg); }
        50% { transform: translate3d(9px,-17px,0) rotate(18deg); }
    }

    @media (max-width: 768px) {
        .space-sun { width: 48px; height: 48px; right: 5%; top: 12%; }
        .space-moon { width: 29px; height: 29px; left: 4%; }
        .planet-one { left: 14%; }
        .planet-two { left: 22%; }
        .planet-three { right: 23%; }
        .planet-four { left: 7%; }
        .planet-five { width: 38px; height: 38px; right: 18%; }
        .planet-six { width: 32px; height: 32px; right: 7%; }
        .planet-seven { left: 43%; }
        .planet-eight { right: 32%; }
    }

    @media (prefers-reduced-motion: reduce) {
        .space-sun, .space-moon, .space-planet { animation: none !important; }
    }
    /* =====================================================
       SOLAR SYSTEM ANIMATION — 8 PLANET + PLUTO + 1 MOON + SUN
       Semua orbit bergerak mengelilingi matahari; konten tetap di atasnya.
       ===================================================== */
    .space-animation {
        position: fixed !important;
        inset: 0 !important;
        z-index: 0 !important;
        pointer-events: none !important;
        overflow: hidden !important;
        opacity: .88;
    }
    .solar-system {
        position: absolute;
        width: min(94vmin, 900px);
        height: min(94vmin, 900px);
        right: -5vmin;
        top: -14vmin;
    }
    .solar-sun {
        position: absolute;
        width: 68px;
        height: 68px;
        left: 50%; top: 50%;
        transform: translate(-50%, -50%);
        border-radius: 50%;
        background: radial-gradient(circle at 32% 28%, #fffbd7 0 8%, #ffe36b 25%, #ffad24 62%, #e94c12 100%);
        box-shadow: 0 0 22px 9px rgba(255,190,55,.52), 0 0 65px 28px rgba(255,139,20,.25), 0 0 125px rgba(255,111,0,.15);
        animation: sunPulse 5s ease-in-out infinite;
    }
    .solar-sun:after {
        content:""; position:absolute; inset:-10px; border:1px solid rgba(255,211,120,.3); border-radius:50%;
    }
    .orbit {
        position:absolute;
        left:50%; top:50%;
        border:1px solid rgba(145,190,235,.18);
        border-radius:50%;
        transform:translate(-50%,-50%);
        animation: orbitSpin var(--period) linear infinite;
    }
    .orbit-body {
        position:absolute;
        left:50%; top:0;
        transform:translate(-50%,-50%);
        width:var(--size); height:var(--size);
        border-radius:50%;
        background:var(--planet);
        box-shadow:inset -6px -6px 10px rgba(0,0,0,.4), 0 0 13px rgba(120,190,255,.22);
    }
    .orbit-mercury { width:118px; height:82px; --period:8s; }
    .orbit-venus   { width:174px; height:122px; --period:13s; }
    .orbit-earth   { width:238px; height:166px; --period:19s; }
    .orbit-mars    { width:306px; height:214px; --period:27s; }
    .orbit-jupiter { width:410px; height:286px; --period:39s; }
    .orbit-saturn  { width:530px; height:370px; --period:53s; }
    .orbit-uranus  { width:660px; height:462px; --period:69s; }
    .orbit-neptune { width:790px; height:552px; --period:86s; }
    .orbit-pluto   { width:875px; height:612px; --period:105s; border-style:dashed; opacity:.65; }
    .mercury { --size:8px; --planet:radial-gradient(circle at 30% 28%,#ddd8cc,#817d78 75%); }
    .venus { --size:13px; --planet:radial-gradient(circle at 30% 28%,#fff0bd,#c78c50 75%); }
    .earth { --size:16px; --planet:radial-gradient(circle at 30% 28%,#c8ffff,#35a8d7 45%,#174b9c 78%); }
    .mars { --size:11px; --planet:radial-gradient(circle at 30% 28%,#ffc0a0,#bd4e32 75%); }
    .jupiter { --size:34px; --planet:repeating-linear-gradient(0deg,#c98e5c 0 5px,#f0d1a0 5px 10px,#9f684b 10px 14px); }
    .saturn { --size:29px; --planet:radial-gradient(circle at 30% 28%,#ffe6b5,#d99a58 65%,#8b5638); }
    .uranus { --size:23px; --planet:radial-gradient(circle at 30% 28%,#e0ffff,#70cbd0 70%,#397c91); }
    .neptune { --size:22px; --planet:radial-gradient(circle at 30% 28%,#b9ccff,#4169c5 70%,#263d82); }
    .pluto { --size:7px; --planet:radial-gradient(circle at 30% 28%,#eee0d0,#8f776b 75%); }
    .saturn .saturn-ring {
        position:absolute; width:2.05em; height:.62em; left:50%; top:50%;
        border:2px solid rgba(255,222,170,.8); border-left-color:rgba(255,222,170,.3);
        border-right-color:rgba(255,222,170,.3); border-radius:50%; transform:translate(-50%,-50%) rotate(-18deg);
    }
    .earth-moon-orbit {
        position:absolute; width:30px; height:30px; left:50%; top:50%;
        border:1px solid rgba(220,235,255,.22); border-radius:50%;
        transform:translate(-50%,-50%); animation:moonOrbit 3.5s linear infinite;
    }
    .earth-moon { position:absolute; width:5px; height:5px; border-radius:50%; right:-2px; top:50%;
        background:radial-gradient(circle at 30% 30%,#fff,#aabbd3); box-shadow:0 0 7px rgba(220,235,255,.7);
    }
    @keyframes orbitSpin { from { transform:translate(-50%,-50%) rotate(0deg); } to { transform:translate(-50%,-50%) rotate(360deg); } }
    @keyframes moonOrbit { from { transform:translate(-50%,-50%) rotate(0deg); } to { transform:translate(-50%,-50%) rotate(360deg); } }
    @media(max-width:768px) {
        .solar-system { width: min(115vmin,700px); height:min(115vmin,700px); right:-40vmin; top:2vmin; opacity:.7; }
        .orbit-uranus { width:78vmin; height:55vmin; }
        .orbit-neptune { width:94vmin; height:66vmin; }
        .orbit-pluto { width:105vmin; height:74vmin; }
        .solar-sun { width:48px; height:48px; }
    }
    @media(prefers-reduced-motion:reduce) {
        .orbit,.earth-moon-orbit,.solar-sun { animation:none !important; }
    }

    div.stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(100, 190, 255, 0.25);
        background: rgba(17, 34, 62, 0.85);
        color: #eaf5ff;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    div.stButton > button:hover {
        border-color: #36d9ff;
        color: #ffffff;
        background: rgba(27, 66, 105, 0.95);
        transform: translateY(-2px);
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(
            100deg,
            #087ca8,
            #1760a7
        );
        border: 1px solid #40dcff;
        color: #ffffff;
    }

    .hero-title {
        font-size: clamp(32px, 5vw, 54px);
        font-weight: 850;
        line-height: 1.15;
        letter-spacing: -1.5px;
        color: #ffffff;
        margin-bottom: 18px;
    }

    .hero-title span {
        color: #40dcff;
        text-shadow: 0 0 25px rgba(64, 220, 255, 0.3);
    }

    .hero-sub {
        color: #b9c8df;
        font-size: 16px;
        line-height: 1.8;
        max-width: 650px;
    }

    .hero-panel {
        background: linear-gradient(
            145deg,
            rgba(31, 68, 112, 0.65),
            rgba(9, 20, 42, 0.9)
        );
        border: 1px solid rgba(89, 196, 255, 0.35);
        border-radius: 22px;
        padding: 30px;
        box-shadow: 0 15px 50px rgba(0, 0, 0, 0.25);
        text-align: center;
    }

    .hero-panel h2 {
        color: #ffffff;
        font-size: 27px;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .hero-panel p {
        color: #c5d7ed;
        line-height: 1.7;
    }

    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 9px;
        margin-top: 25px;
    }

    .pill {
        border: 1px solid rgba(75, 206, 255, 0.4);
        background: rgba(20, 75, 110, 0.3);
        color: #9eeaff;
        padding: 7px 13px;
        border-radius: 30px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.5px;
    }

    .section-title {
        color: #ffffff;
        font-size: 27px;
        font-weight: 800;
        margin-top: 35px;
        margin-bottom: 8px;
    }

    .section-subtitle {
        color: #aabbd3;
        font-size: 14px;
        margin-bottom: 22px;
    }

    .stat-card {
        background: rgba(17, 36, 65, 0.75);
        border: 1px solid rgba(80, 170, 230, 0.25);
        border-radius: 16px;
        padding: 20px;
        min-height: 115px;
    }

    .stat-label {
        color: #9db4d1;
        font-size: 12px;
        margin-bottom: 9px;
    }

    .stat-value {
        color: #49dcff;
        font-size: 25px;
        font-weight: 800;
    }

    .feature-card {
        background: linear-gradient(
            145deg,
            rgba(19, 43, 76, 0.9),
            rgba(8, 19, 39, 0.95)
        );
        border: 1px solid rgba(89, 165, 220, 0.23);
        border-radius: 17px;
        padding: 22px;
        min-height: 175px;
        margin-bottom: 12px;
        transition: 0.2s ease;
    }

    .feature-card:hover {
        border-color: #3bdcff;
        transform: translateY(-3px);
    }

    .feature-icon {
        font-size: 27px;
        margin-bottom: 12px;
    }

    .feature-card h3 {
        font-size: 17px;
        color: #ffffff;
        margin-bottom: 8px;
    }

    .feature-card p {
        color: #aebfd7;
        font-size: 13px;
        line-height: 1.6;
        margin-bottom: 0;
    }

    .cta-box {
        background: linear-gradient(
            110deg,
            rgba(15, 66, 103, 0.95),
            rgba(19, 34, 72, 0.95)
        );
        border: 1px solid rgba(76, 204, 255, 0.4);
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        margin-top: 35px;
    }

    .cta-box h2 {
        color: #ffffff;
        font-size: 25px;
        font-weight: 800;
    }

    .cta-box p {
        color: #c0d6eb;
    }

    .footer-line {
        border-top: 1px solid rgba(130, 170, 220, 0.2);
        margin-top: 45px;
        padding-top: 20px;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .hero-panel {
            padding: 22px;
        }

        .hero-title {
            font-size: 34px;
        }

        .section-title {
            font-size: 23px;
        }

        .stat-card {
            padding: 14px;
        }

        .stat-value {
            font-size: 21px;
        }
    }
    </style>
    """, unsafe_allow_html=True)


def show_galaxy_effects():
    stars = "".join([
        (
            f'<i style="top:{(i * 17) % 97}%; '
            f'left:{(i * 29) % 99}%; '
            f'animation-delay:{(i % 5) * 0.5}s;"></i>'
        )
        for i in range(1, 16)
    ])

    render_html(f"""
    <div class="galaxy-stars">
        {stars}
    </div>

    <div class="shooting-stars">
        <span></span>
        <span></span>
        <span></span>
    </div>
    """)


def show_planet_animation():
    """Tata surya animasi: Matahari, 8 planet, Pluto, dan Bulan Bumi."""
    render_html("""
    <div class="space-animation" aria-hidden="true">
      <div class="solar-system">
        <div class="solar-sun" title="Matahari"></div>
        <div class="orbit orbit-mercury"><div class="orbit-body mercury" title="Merkurius"></div></div>
        <div class="orbit orbit-venus"><div class="orbit-body venus" title="Venus"></div></div>
        <div class="orbit orbit-earth">
          <div class="orbit-body earth" title="Bumi">
            <div class="earth-moon-orbit"><div class="earth-moon" title="Bulan"></div></div>
          </div>
        </div>
        <div class="orbit orbit-mars"><div class="orbit-body mars" title="Mars"></div></div>
        <div class="orbit orbit-jupiter"><div class="orbit-body jupiter" title="Jupiter"></div></div>
        <div class="orbit orbit-saturn"><div class="orbit-body saturn" title="Saturnus"><span class="saturn-ring"></span></div></div>
        <div class="orbit orbit-uranus"><div class="orbit-body uranus" title="Uranus"></div></div>
        <div class="orbit orbit-neptune"><div class="orbit-body neptune" title="Neptunus"></div></div>
        <div class="orbit orbit-pluto"><div class="orbit-body pluto" title="Pluto"></div></div>
      </div>
    </div>
    """)


def show_brand_header():
    if LOGO_FILE.is_file():
        logo_col, title_col = st.columns([1, 4])

        with logo_col:
            st.image(str(LOGO_FILE), width=145)

        with title_col:
            render_html("""
            <div style="padding:10px 0 8px 5px;">
                <div style="
                    font-size:30px;
                    font-weight:900;
                    letter-spacing:.5px;
                    color:#f4fbff;
                ">
                    SALVA <span style="color:#40dcff;">N FRIENDS</span>
                </div>

                <div style="
                    font-size:11px;
                    letter-spacing:2px;
                    color:#9bb5d5;
                    font-weight:700;
                    margin-top:5px;
                ">
                    TRADING ECOSYSTEM • ANALYZE • LEARN • GROW
                </div>
            </div>
            """)
    else:
        st.warning(
            "File logo.png tidak ditemukan. "
            "Letakkan logo.png satu folder dengan dashboard.py."
        )



# ============================================================
# MARKET TICKER TAPE — LQ45 & BLUECHIP
# ============================================================
MARKET_WATCHLIST = [
    "BBCA.JK", "BBRI.JK", "BMRI.JK", "BBNI.JK", "TLKM.JK",
    "ASII.JK", "ICBP.JK", "INDF.JK", "UNTR.JK", "AMRT.JK",
    "KLBF.JK", "PGAS.JK", "PTBA.JK", "ANTM.JK", "CPIN.JK",
    "JSMR.JK",
]


@st.cache_data(ttl=900, show_spinner=False)
def get_market_ticker_data():
    """Harga penutupan terbaru dan perubahan harian watchlist LQ45/bluechip."""
    rows = []
    try:
        raw = yf.download(
            tickers=" ".join(MARKET_WATCHLIST),
            period="5d",
            interval="1d",
            group_by="ticker",
            auto_adjust=False,
            progress=False,
            threads=True,
        )
        if raw is None or raw.empty:
            return []

        for ticker in MARKET_WATCHLIST:
            try:
                if isinstance(raw.columns, pd.MultiIndex):
                    if ticker not in raw.columns.get_level_values(0):
                        continue
                    part = raw[ticker].copy()
                else:
                    part = raw.copy()

                if "Close" not in part.columns:
                    continue
                close = pd.to_numeric(part["Close"], errors="coerce").dropna()
                if len(close) < 1:
                    continue

                last = float(close.iloc[-1])
                prev = float(close.iloc[-2]) if len(close) > 1 else last
                pct = ((last - prev) / prev * 100) if prev else 0.0
                rows.append({
                    "ticker": ticker.replace(".JK", ""),
                    "price": last,
                    "change": pct,
                })
            except Exception:
                continue
    except Exception:
        return []
    return rows


def show_market_ticker_tape():
    rows = get_market_ticker_data()
    if not rows:
        st.caption("Market ticker LQ45 & Bluechip: data harga sementara belum tersedia.")
        return

    items = []
    for row in rows:
        up = row["change"] >= 0
        color = "#20d6a2" if up else "#ff647c"
        arrow = "▲" if up else "▼"
        items.append(
            f'<span class="market-ticker-item">'
            f'<b>{row["ticker"]}</b>'
            f'<span>Rp {row["price"]:,.0f}</span>'
            f'<strong style="color:{color}">{arrow} {row["change"]:+.2f}%</strong>'
            f'</span>'
        )

    ticker_items = "".join(items)
    render_html(f"""
    <style>
      .market-ticker-wrap {{
        width:100%; overflow:hidden; white-space:nowrap;
        margin:14px 0 22px; padding:11px 0;
        background:linear-gradient(90deg,rgba(10,31,57,.96),rgba(14,47,77,.96));
        border:1px solid rgba(64,220,255,.32); border-radius:12px;
        box-shadow:0 5px 22px rgba(0,0,0,.18);
      }}
      .market-ticker-track {{
        display:inline-flex; align-items:center; width:max-content;
        animation:marketTickerMove 55s linear infinite;
      }}
      .market-ticker-wrap:hover .market-ticker-track {{ animation-play-state:paused; }}
      .market-ticker-item {{
        display:inline-flex; align-items:center; gap:9px;
        padding:0 22px; border-right:1px solid rgba(160,190,220,.18);
        font-size:12px; color:#dcecff;
      }}
      .market-ticker-item b {{ color:#52ddff; letter-spacing:.4px; }}
      .market-ticker-item strong {{ font-size:11px; }}
      .market-ticker-label {{
        color:#8fa9c8; font-size:10px; font-weight:800;
        letter-spacing:1.4px; padding:0 14px 7px;
      }}
      @keyframes marketTickerMove {{
        from {{ transform:translateX(0); }}
        to {{ transform:translateX(-50%); }}
      }}
      @media(prefers-reduced-motion:reduce) {{
        .market-ticker-track {{ animation:none; }}
      }}
    </style>
    <div class="market-ticker-wrap">
      <div class="market-ticker-label">LIVE MARKET WATCH · </div>
      <div class="market-ticker-track">{ticker_items}{ticker_items}</div>
    </div>
    """)


# ============================================================
# MARKET MOVERS — ranking saham BEI berdasarkan OHLCV Yahoo Finance
# ============================================================
@st.cache_data(ttl=1200, show_spinner=False)
def get_market_movers_data():
    """Unduh data harian saham dari daftar idx_tickers.csv untuk ranking mover."""
    tickers = load_public_tickers()
    if not tickers:
        return pd.DataFrame()

    rows = []
    # Batch download membantu mengurangi permintaan individual ke Yahoo Finance.
    for start in range(0, len(tickers), 80):
        batch = tickers[start:start + 80]
        try:
            raw = yf.download(
                tickers=batch, period="5d", interval="1d",
                group_by="ticker", auto_adjust=False,
                progress=False, threads=True, timeout=25
            )
            if raw is None or raw.empty:
                continue

            for ticker in batch:
                try:
                    if isinstance(raw.columns, pd.MultiIndex):
                        levels = raw.columns.get_level_values(0)
                        if ticker in levels:
                            part = raw[ticker]
                        elif ticker in raw.columns.get_level_values(-1):
                            part = raw.xs(ticker, axis=1, level=-1)
                        else:
                            continue
                    else:
                        if len(batch) != 1:
                            continue
                        part = raw

                    if not {"Close", "Volume"}.issubset(part.columns):
                        continue
                    close = pd.to_numeric(part["Close"], errors="coerce").dropna()
                    volume = pd.to_numeric(part["Volume"], errors="coerce").dropna()
                    if len(close) < 2 or len(volume) < 1:
                        continue
                    last_close = float(close.iloc[-1])
                    prev_close = float(close.iloc[-2])
                    last_volume = int(volume.iloc[-1])
                    if prev_close <= 0:
                        continue
                    change_pct = (last_close - prev_close) / prev_close * 100
                    rows.append({
                        "Kode Saham": ticker.replace(".JK", ""),
                        "Harga Terakhir (Rp)": last_close,
                        "Perubahan (%)": change_pct,
                        "Volume": last_volume,
                        "Value Estimasi (Rp)": last_close * last_volume,
                    })
                except Exception:
                    continue
        except Exception:
            continue

    return pd.DataFrame(rows)




# ============================================================
# FOREIGN FLOW — sumber IDX / ZAPI dari script Foreign Activity
# ============================================================
IDX_FOREIGN_ENDPOINT = "https://www.idx.co.id/primary/TradingSummary/GetStockSummary"
ZAPI_FOREIGN_ENDPOINT = "https://api.zapi.ink/v1/finance:idx/foreign-flow"


def _foreign_number(value):
    try:
        if value is None or pd.isna(value):
            return 0.0
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return 0.0


def _foreign_secret():
    try:
        key = st.secrets.get("ZAPI_API_KEY", "") or st.secrets.get("ZAP_API_KEY", "")
        if key:
            return str(key).strip()
    except Exception:
        pass
    return os.getenv("ZAPI_API_KEY", "") or os.getenv("ZAP_API_KEY", "")


def _normalize_foreign_rows(rows, source):
    records = []
    for row in rows:
        if source == "ZAPI":
            ticker = re.sub(r"[^A-Z0-9]", "", str(row.get("code") or "").upper().strip())
            close = _foreign_number(row.get("close"))
            buy = _foreign_number(row.get("foreignBuyShares"))
            sell = _foreign_number(row.get("foreignSellShares"))
            net = _foreign_number(row.get("netForeignShares"))
            name = str(row.get("name") or ticker)
            volume = _foreign_number(row.get("volume"))
        else:
            ticker = re.sub(r"[^A-Z0-9]", "", str(row.get("StockCode") or row.get("Code") or "").upper().strip())
            close = _foreign_number(row.get("Close", row.get("ClosingPrice", 0)))
            buy = _foreign_number(row.get("ForeignBuy", 0))
            sell = _foreign_number(row.get("ForeignSell", 0))
            net = buy - sell
            name = str(row.get("StockName") or row.get("Name") or ticker)
            volume = _foreign_number(row.get("Volume", row.get("TradedVolume", 0)))
        if not ticker or len(ticker) > 6 or close <= 0 or not (buy or sell or net):
            continue
        records.append({
            "Kode Saham": ticker,
            "Nama Saham": name,
            "Harga Penutupan": close,
            "Foreign Buy (Lot)": buy / 100,
            "Foreign Sell (Lot)": sell / 100,
            "Net Foreign (Lot)": net / 100,
            "Foreign Buy Est. (Rp)": buy * close,
            "Foreign Sell Est. (Rp)": sell * close,
            "Net Foreign Est. (Rp)": net * close,
            "Volume": volume,
        })
    frame = pd.DataFrame(records)
    if not frame.empty:
        frame = frame.drop_duplicates(subset=["Kode Saham"], keep="last")
    return frame


@st.cache_data(ttl=300, show_spinner=False)
def get_foreign_flow_data(target_iso, api_key=""):
    """Ambil seluruh data foreign flow untuk tanggal yang diminta."""
    target = date.fromisoformat(target_iso)
    errors = []
    for offset in range(12):
        day = target - timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        date_text = day.strftime("%Y%m%d")

        if api_key:
            try:
                headers = {"Accept": "application/json", "x-api-key": api_key, "User-Agent": "Mozilla/5.0"}
                params = {"date": date_text, "sort": "net", "length": 200, "start": 0}
                response = requests.get(ZAPI_FOREIGN_ENDPOINT, headers=headers, params=params, timeout=(10, 25))
                response.raise_for_status()
                payload = response.json()
                outer = payload.get("data", payload) if isinstance(payload, dict) else {}
                rows = outer.get("data", []) if isinstance(outer, dict) else outer
                total = int(_foreign_number(outer.get("total", len(rows)))) if isinstance(outer, dict) else len(rows)
                all_rows = list(rows) if isinstance(rows, list) else []
                start = len(all_rows)
                while start < total and start < 4000:
                    params["start"] = start
                    response = requests.get(ZAPI_FOREIGN_ENDPOINT, headers=headers, params=params, timeout=(10, 25))
                    response.raise_for_status()
                    payload = response.json()
                    outer = payload.get("data", payload) if isinstance(payload, dict) else {}
                    batch = outer.get("data", []) if isinstance(outer, dict) else []
                    if not batch:
                        break
                    all_rows.extend(batch)
                    start += len(batch)
                frame = _normalize_foreign_rows(all_rows, "ZAPI")
                if not frame.empty:
                    return frame, day.isoformat(), "ZAPI", errors
                errors.append(f"{date_text}: data ZAPI kosong")
            except Exception as exc:
                errors.append(f"ZAPI {date_text}: {str(exc)[:160]}")

        try:
            params = {"length": 9999, "start": 0, "date": date_text}
            headers = {
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
                "Referer": "https://www.idx.co.id/",
                "Origin": "https://www.idx.co.id",
                "User-Agent": "Mozilla/5.0 (compatible; MarketMovers/1.0)",
            }
            response = requests.get(IDX_FOREIGN_ENDPOINT, params=params, headers=headers, timeout=(8, 25))
            response.raise_for_status()
            payload = response.json()
            rows = payload.get("data", []) if isinstance(payload, dict) else []
            if isinstance(rows, dict):
                rows = rows.get("data", rows.get("items", rows.get("results", [])))
            frame = _normalize_foreign_rows(rows if isinstance(rows, list) else [], "IDX")
            if not frame.empty:
                return frame, day.isoformat(), "IDX/BEI", errors
            errors.append(f"{date_text}: kolom ForeignBuy/ForeignSell kosong")
        except Exception as exc:
            errors.append(f"IDX {date_text}: {str(exc)[:160]}")
            if "403" in str(exc) or "429" in str(exc):
                break
    return pd.DataFrame(), None, "Tidak tersedia", errors



def _foreign_poster_font(size, bold=False):
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


def _foreign_compact(value, signed=False):
    value = float(value or 0)
    sign = "+" if signed and value > 0 else ("−" if value < 0 else "")
    value = abs(value)
    if value >= 1_000_000_000_000:
        text = f"{value / 1_000_000_000_000:.2f}T"
    elif value >= 1_000_000_000:
        text = f"{value / 1_000_000_000:.2f}B"
    elif value >= 1_000_000:
        text = f"{value / 1_000_000:.2f}M"
    elif value >= 1_000:
        text = f"{value / 1_000:.1f}K"
    else:
        text = f"{value:,.0f}"
    return sign + text


def build_foreign_activity_poster(frame, actual_date):
    """Buat poster JPG gabungan Top Net Foreign Buy dan Sell."""
    width, height = 1600, 2300
    margin, table_top, row_h, rows_count = 58, 860, 57, 20
    table_h = 1310

    accent = "#55E6C1"
    sell_accent = "#FF9AAB"
    canvas = Image.new("RGB", (width, height), "#101329")
    draw = ImageDraw.Draw(canvas)

    top_rgb, bottom_rgb = (12, 17, 43), (39, 23, 57)
    for y in range(height):
        t = y / max(1, height - 1)
        eased = t * t * (3 - 2 * t)
        color = tuple(int(top_rgb[i] * (1-eased) + bottom_rgb[i] * eased) for i in range(3))
        draw.line((0, y, width, y), fill=color)

    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((width//2-570, -300, width//2+570, 590), fill=(85, 230, 193, 62))
    gd.ellipse((-420, height-1050, 560, height+120), fill=(104, 91, 220, 38))
    gd.ellipse((width-500, height-900, width+280, height+180), fill=(220, 105, 153, 25))
    glow = glow.filter(ImageFilter.GaussianBlur(145))
    base = canvas.convert("RGBA")
    base.alpha_composite(glow)
    canvas = base.convert("RGB")
    draw = ImageDraw.Draw(canvas)

    white, muted = "#F4F8F6", "#AFC4BD"
    font_brand = _foreign_poster_font(31, True)
    font_title = _foreign_poster_font(72, True)
    font_mid = _foreign_poster_font(39)
    font_label = _foreign_poster_font(29)
    font_value = _foreign_poster_font(43, True)
    font_head = _foreign_poster_font(27, True)
    font_cell = _foreign_poster_font(25)
    font_bold = _foreign_poster_font(25, True)
    font_small = _foreign_poster_font(20)

    # Logo asli dari folder project (logo.png), tanpa mengganti aset.
    logo_file = LOGO_FILE if "LOGO_FILE" in globals() else None
    logo_bottom = 0
    if logo_file and Path(logo_file).is_file():
        try:
            logo = Image.open(logo_file).convert("RGBA")
            logo.thumbnail((360, 235), Image.Resampling.LANCZOS)
            lx, ly = (width-logo.width)//2, 34+(235-logo.height)//2
            draw.rounded_rectangle((lx-34, ly-22, lx+logo.width+34, ly+logo.height+22),
                                   radius=30, fill="#202342", outline=accent, width=2)
            canvas.paste(logo, (lx, ly), logo)
            draw = ImageDraw.Draw(canvas)
            logo_bottom = ly + logo.height
        except Exception:
            pass

    def centered(text, y, font, fill):
        box = draw.textbbox((0, 0), text, font=font)
        draw.text(((width-(box[2]-box[0]))//2, y), text, font=font, fill=fill)

    brand_y = max(286, logo_bottom + 34)
    centered("SALVA N FRIENDS", brand_y, font_brand, "#BFEDE2")
    title_y = brand_y + 50
    centered("FOREIGN ACTIVITY", title_y, font_title, accent)
    centered("FULLDAY MARKET FLOW", title_y+91, font_mid, white)

    date_label = pd.to_datetime(actual_date).strftime("%d %B %Y")
    date_text = f"DAILY FOREIGN FLOW   •   {date_label}"
    box = draw.textbbox((0, 0), date_text, font=font_label)
    pill_w = box[2] + 66
    pill_x, pill_y = (width-pill_w)//2, title_y+151
    draw.rounded_rectangle((pill_x, pill_y, pill_x+pill_w, pill_y+64), radius=28, fill="#DCEBE5")
    draw.text((pill_x+33, pill_y+15), date_text, font=font_label, fill="#14231F")

    card_y1, card_y2 = pill_y+102, pill_y+315
    draw.rounded_rectangle((margin, card_y1, width-margin, card_y2), radius=25,
                           outline="#BFEDE2", width=2, fill="#202442")
    centered("A L L   M A R K E T   T R A N S A C T I O N", card_y1+23, font_label, white)
    draw.line((margin+2, card_y1+76, width-margin-2, card_y1+76), fill="#41466C", width=2)

    buy_total = float(frame["Foreign Buy Est. (Rp)"].sum())
    sell_total = float(frame["Foreign Sell Est. (Rp)"].sum())
    net_total = float(frame["Net Foreign Est. (Rp)"].sum())
    metrics = [("FOREIGN BUY", _foreign_compact(buy_total), accent),
               ("FOREIGN SELL", _foreign_compact(-sell_total, True), sell_accent),
               ("NET FOREIGN", _foreign_compact(net_total, True), accent)]
    col_w = (width-2*margin)/3
    for idx, (label, value, color) in enumerate(metrics):
        cx = margin + col_w*(idx+.5)
        b = draw.textbbox((0, 0), label, font=font_label)
        draw.text((int(cx-(b[2]-b[0])/2), card_y1+104), label, font=font_label, fill=muted)
        b = draw.textbbox((0, 0), value, font=font_value)
        draw.text((int(cx-(b[2]-b[0])/2), card_y1+151), value, font=font_value, fill=color)

    buy = frame[frame["Net Foreign (Lot)"] > 0].sort_values(
        "Net Foreign Est. (Rp)", ascending=False).head(rows_count)
    sell = frame[frame["Net Foreign (Lot)"] < 0].sort_values(
        "Net Foreign Est. (Rp)", ascending=True).head(rows_count)

    gap = 34
    panel_w = (width-2*margin-gap)//2
    panels = [(margin, buy, "▲  TOP NET FOREIGN BUY", "#26365A", accent),
              (margin+panel_w+gap, sell, "▼  TOP NET FOREIGN SELL", "#56334C", sell_accent)]

    for x, data, heading, panel_color, row_accent in panels:
        x2 = x+panel_w
        draw.rounded_rectangle((x, table_top, x2, table_top+table_h), radius=20,
                               fill="#171B34", outline="#55527C", width=2)
        draw.rounded_rectangle((x+2, table_top+2, x2-2, table_top+96),
                               radius=18, fill=panel_color)
        b = draw.textbbox((0, 0), heading, font=font_value)
        draw.text((x+(panel_w-(b[2]-b[0]))//2, table_top+19), heading, font=font_value, fill=white)
        sub = "RANKED BY NET VALUE  ·  TOP 20"
        b = draw.textbbox((0, 0), sub, font=font_small)
        draw.text((x+(panel_w-(b[2]-b[0]))//2, table_top+64), sub, font=font_small, fill="#D5E2DD")
        head_y = table_top+98
        draw.rectangle((x+2, head_y, x2-2, head_y+49),
                       fill="#303D65" if row_accent == accent else "#59394F")
        col_x = [x+27, x+116, x+panel_w*.49, x+panel_w*.75]
        for label, px in zip(["#", "CODE", "VALUE*", "VOLUME"], col_x):
            draw.text((int(px), head_y+10), label, font=font_head, fill="#E3ECE8")
        for idx in range(rows_count):
            yy = head_y+49+idx*row_h
            if idx % 2 == 0:
                draw.rectangle((x+2, yy, x2-2, yy+row_h), fill="#202541")
            if idx < len(data):
                row = data.iloc[idx]
                val = _foreign_compact(row["Net Foreign Est. (Rp)"], signed=True)
                vol = _foreign_compact(row["Net Foreign (Lot)"], signed=True)
                draw.text((int(col_x[0]), yy+14), str(idx+1), font=font_cell, fill=muted)
                draw.text((int(col_x[1]), yy+14), str(row["Kode Saham"]), font=font_bold, fill=white)
                draw.text((int(col_x[2]), yy+14), val, font=font_cell, fill=row_accent)
                draw.text((int(col_x[3]), yy+14), vol, font=font_cell, fill=row_accent)

    footer_y = height-105
    footer = "* NILAI RUPIAH ESTIMASI BERDASARKAN HARGA PENUTUPAN  ·  DATA HARIAN BEI / ZAPI"
    b = draw.textbbox((0, 0), footer, font=font_small)
    draw.text(((width-(b[2]-b[0]))//2, footer_y), footer, font=font_small, fill="#D0DDD7")
    centered("SALVA N FRIENDS  ·  INVESTMENT COMMUNITY", footer_y+36, font_small, accent)

    output = BytesIO()
    canvas.save(output, format="JPEG", quality=95, optimize=True, subsampling=0)
    return output.getvalue()


def show_foreign_movers(limit):
    api_key = _foreign_secret()
    with st.spinner("Mengambil data Foreign Buy/Sell dari IDX/ZAPI..."):
        frame, actual_date, source, errors = get_foreign_flow_data(date.today().isoformat(), api_key)

    if frame.empty:
        st.error("Data Foreign Buy/Sell belum berhasil diambil dari sumber IDX/ZAPI.")
        if not api_key:
            st.info("Jika server IDX menolak akses (HTTP 403), tambahkan ZAPI_API_KEY pada Streamlit Secrets.")
        if errors:
            with st.expander("Detail kendala sumber data"):
                for err in errors[-8:]:
                    st.write("• " + err)
        if st.button("🔄 Muat ulang data Foreign", key="foreign_movers_reload"):
            get_foreign_flow_data.clear()
            st.rerun()
        return

    poster_bytes = build_foreign_activity_poster(frame, actual_date)
    st.subheader("🌏 Foreign Activity — Top Net Foreign Buy & Sell")
    st.caption(f"Sumber: {source} · Tanggal data: {actual_date} · Saham dengan foreign flow: {len(frame):,}")
    st.image(poster_bytes, use_container_width=True)
    st.download_button(
        "⬇️ Download Foreign Activity (JPG)",
        data=poster_bytes,
        file_name=f"foreign_activity_salva_n_friends_{actual_date}.jpg",
        mime="image/jpeg",
        type="primary",
        use_container_width=True,
    )
    st.caption("Nilai rupiah merupakan estimasi jumlah saham asing × harga penutupan, bukan nilai transaksi aktual.")
    with st.expander("Detail seluruh saham dengan foreign flow"):
        st.dataframe(frame.sort_values("Net Foreign Est. (Rp)", ascending=False),
                     use_container_width=True, hide_index=True)
    if st.button("🔄 Refresh data Foreign", key="foreign_movers_refresh"):
        get_foreign_flow_data.clear()
        st.rerun()


def show_market_movers():
    st.markdown("# 🚀 Market Movers")
    st.caption("Ranking pergerakan saham BEI berdasarkan data harian. Data mengikuti ketersediaan Yahoo Finance dan dapat tertunda.")

    categories = [
        ("🏆 Top Gainer", "Top Gainer"),
        ("🔻 Top Loser", "Top Loser"),
        ("📊 Top Volume", "Top Volume"),
        ("💰 Top Value", "Top Value"),
        ("🌏 Foreign Activity", "Foreign Activity"),
    ]
    if "market_movers_category" not in st.session_state:
        st.session_state.market_movers_category = "Top Gainer"

    # Lima kategori ditampilkan horizontal; Foreign Buy/Sell digabung menjadi satu menu.
    category_cols = st.columns(len(categories), gap="small")
    for idx, (label, value) in enumerate(categories):
        with category_cols[idx]:
            if st.button(
                label,
                key=f"market_movers_cat_{idx}",
                use_container_width=True,
                type="primary" if st.session_state.market_movers_category == value else "secondary",
            ):
                st.session_state.market_movers_category = value
                st.rerun()

    category = st.session_state.market_movers_category
    limit = st.slider("Jumlah saham ditampilkan", min_value=5, max_value=30, value=10, step=5, key="market_movers_limit")

    if category == "Foreign Activity":
        show_foreign_movers(limit)
        return

    with st.spinner("Mengambil data saham BEI…"):
        df = get_market_movers_data()

    if df.empty:
        st.error("Data saham belum berhasil diambil. Periksa koneksi, idx_tickers.csv, atau coba lagi nanti.")
        if st.button("🔄 Muat ulang Market Movers", key="market_movers_reload"):
            get_market_movers_data.clear()
            st.rerun()
        return

    if category == "Top Gainer":
        result = df.sort_values("Perubahan (%)", ascending=False).head(limit)
    elif category == "Top Loser":
        result = df.sort_values("Perubahan (%)", ascending=True).head(limit)
    elif category == "Top Volume":
        result = df.sort_values("Volume", ascending=False).head(limit)
    else:  # Top Value (estimasi nilai transaksi)
        result = df.sort_values("Value Estimasi (Rp)", ascending=False).head(limit)

    display = result.copy()
    display["Harga Terakhir (Rp)"] = display["Harga Terakhir (Rp)"].map(lambda x: f"Rp {x:,.2f}")
    display["Perubahan (%)"] = display["Perubahan (%)"].map(lambda x: f"{x:+.2f}%")
    display["Volume"] = display["Volume"].map(lambda x: f"{x:,.0f}")
    display["Value Estimasi (Rp)"] = display["Value Estimasi (Rp)"].map(lambda x: f"Rp {x:,.0f}")

    st.subheader(f"📊 {category}")

    # Styling warna-warni: zebra rows, highlight perubahan positif/negatif,
    # dan aksen berbeda pada kolom harga, volume, serta value.
    def style_market_table(table):
        styles = pd.DataFrame("", index=table.index, columns=table.columns)
        for row_idx in range(len(table)):
            base = "background-color: #101d36; color: #eaf2ff;" if row_idx % 2 == 0 else "background-color: #172947; color: #eaf2ff;"
            styles.iloc[row_idx, :] = base
        if "Perubahan (%)" in table.columns:
            for row_idx, value in enumerate(result["Perubahan (%)"].tolist()):
                styles.iloc[row_idx, table.columns.get_loc("Perubahan (%)")] = (
                    "background-color: #123f35; color: #45e0a5; font-weight: 800;" if value >= 0
                    else "background-color: #4a2332; color: #ff8297; font-weight: 800;"
                )
        if "Kode Saham" in table.columns:
            styles["Kode Saham"] = "background-color: #183d66; color: #5de0ff; font-weight: 800;"
        if "Volume" in table.columns:
            styles["Volume"] = "background-color: #30254f; color: #d0b8ff; font-weight: 700;"
        if "Value Estimasi (Rp)" in table.columns:
            styles["Value Estimasi (Rp)"] = "background-color: #45351d; color: #ffd37a; font-weight: 700;"
        return styles

    styled_display = display.style.apply(style_market_table, axis=None).set_table_styles([
        {"selector": "th", "props": [("background-color", "#087ca8"), ("color", "white"), ("font-weight", "bold"), ("border", "1px solid #29466b"), ("padding", "10px")]},
        {"selector": "td", "props": [("border", "1px solid #243b5d"), ("padding", "9px")]},
        {"selector": "table", "props": [("border-collapse", "collapse"), ("width", "100%"), ("border-radius", "10px")]},
    ])
    st.dataframe(styled_display, use_container_width=True, hide_index=True)
    st.caption("Value adalah estimasi harga penutupan × volume harian, bukan nilai transaksi resmi IDX. Bukan rekomendasi investasi.")

    if st.button("🔄 Refresh data", key="market_movers_refresh"):
        get_market_movers_data.clear()
        st.rerun()

def public_navigation():
    if "public_page" not in st.session_state:
        st.session_state.public_page = "Home"

    cols = st.columns(len(MENU_ITEMS))

    for i, menu in enumerate(MENU_ITEMS):
        with cols[i]:
            active = st.session_state.public_page == menu

            if st.button(
                menu,
                key=f"public_nav_{i}",
                use_container_width=True,
                type="primary" if active else "secondary"
            ):
                st.session_state.public_page = menu
                st.rerun()

    show_market_ticker_tape()


def login_button(button_key):
    if st.button(
        "🔐 LOGIN / MASUK APLIKASI",
        use_container_width=True,
        type="primary",
        key=button_key
    ):
        st.session_state.show_login = True
        st.rerun()


@st.cache_data(ttl=3600, show_spinner=False)
def load_public_tickers():
    if not TICKER_FILE.exists():
        return []

    try:
        df = pd.read_csv(TICKER_FILE)

        if df.empty:
            return []

        candidates = [
            "Ticker", "ticker",
            "Symbol", "symbol",
            "Kode", "kode",
            "Emiten", "emiten",
        ]

        col = next(
            (c for c in candidates if c in df.columns),
            df.columns[0]
        )

        tickers = (
            df[col]
            .dropna()
            .astype(str)
            .str.strip()
            .tolist()
        )

        result = []

        for ticker in tickers:
            ticker = ticker.upper()

            if not ticker:
                continue

            if not ticker.endswith(".JK"):
                ticker += ".JK"

            if ticker not in result:
                result.append(ticker)

        return result

    except Exception:
        return []


@st.cache_data(ttl=900, show_spinner=False)
def download_price(ticker):
    """Unduh OHLCV harian; cache dipersingkat agar tombol bisa mencoba data baru."""
    try:
        df = yf.download(
            ticker,
            period="6mo",
            interval="1d",
            progress=False,
            auto_adjust=False,
            threads=False,
            timeout=20
        )
        if df is None or df.empty:
            return pd.DataFrame()

        # yfinance versi baru dapat mengembalikan MultiIndex dalam dua susunan.
        if isinstance(df.columns, pd.MultiIndex):
            if ticker in df.columns.get_level_values(-1):
                df = df.xs(ticker, axis=1, level=-1)
            elif ticker in df.columns.get_level_values(0):
                df = df[ticker]
            else:
                df.columns = df.columns.get_level_values(0)

        required = ["Open", "High", "Low", "Close", "Volume"]
        if not all(col in df.columns for col in required):
            return pd.DataFrame()

        result = df[required].copy()
        for col in required:
            result[col] = pd.to_numeric(result[col], errors="coerce")
        return result.dropna(subset=["Open", "High", "Low", "Close"])
    except Exception:
        return pd.DataFrame()


def calculate_public_signals(ticker, df):
    """Hitung indikator dan SELALU kembalikan baris untuk saham yang datanya tersedia.

    Kriteria BSJP/MACD tetap sama; saham yang tidak lolos diberi status BELUM ADA
    agar harga dan indikatornya tetap terlihat di dashboard.
    """
    if df is None or df.empty:
        return None

    try:
        close = pd.to_numeric(df["Close"], errors="coerce")
        open_price = pd.to_numeric(df["Open"], errors="coerce")
        high = pd.to_numeric(df["High"], errors="coerce")
        low = pd.to_numeric(df["Low"], errors="coerce")
        volume = pd.to_numeric(df["Volume"], errors="coerce").fillna(0)

        valid = pd.DataFrame({
            "Open": open_price, "High": high, "Low": low,
            "Close": close, "Volume": volume
        }).dropna(subset=["Open", "High", "Low", "Close"])
        if valid.empty:
            return None

        last = valid.iloc[-1]
        current_close = float(last["Close"])
        base = {
            "Kode Saham": ticker.replace(".JK", ""),
            "Tanggal": valid.index[-1].strftime("%d-%m-%Y") if hasattr(valid.index[-1], "strftime") else str(valid.index[-1]),
            "Harga": round(current_close, 2),
            "Volume": int(last["Volume"]) if pd.notna(last["Volume"]) else 0,
            "Trend": "-",
            "RSI": None,
            "Stoch RSI": None,
            "MACD": None,
            "Signal": "DATA BELUM CUKUP",
            "Keterangan": "Data historis belum cukup untuk menghitung seluruh indikator."
        }

        if len(valid) < 55:
            return base

        close = valid["Close"].astype(float)
        open_price = valid["Open"].astype(float)
        high = valid["High"].astype(float)
        low = valid["Low"].astype(float)
        volume = valid["Volume"].astype(float)

        ema20 = close.ewm(span=20, adjust=False).mean()
        ema50 = close.ewm(span=50, adjust=False).mean()
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        macd_signal = macd.ewm(span=9, adjust=False).mean()

        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.ewm(alpha=1 / 14, min_periods=14).mean()
        avg_loss = loss.ewm(alpha=1 / 14, min_periods=14).mean()
        rs = avg_gain / avg_loss.replace(0, float("nan"))
        rsi = (100 - (100 / (1 + rs))).fillna(50)
        rsi_min = rsi.rolling(14).min()
        rsi_max = rsi.rolling(14).max()
        stoch_rsi = (((rsi - rsi_min) / (rsi_max - rsi_min).replace(0, float("nan"))) * 100).fillna(50)

        current_open = float(open_price.iloc[-1])
        current_high = float(high.iloc[-1])
        current_low = float(low.iloc[-1])
        current_volume = float(volume.iloc[-1])
        current_rsi = float(rsi.iloc[-1])
        current_stoch = float(stoch_rsi.iloc[-1])
        current_macd = float(macd.iloc[-1])
        current_macd_signal = float(macd_signal.iloc[-1])
        previous_macd = float(macd.iloc[-2])
        previous_macd_signal = float(macd_signal.iloc[-2])

        golden_cross = previous_macd <= previous_macd_signal and current_macd > current_macd_signal
        candle_range = current_high - current_low
        bullish_candle = current_close > current_open
        if candle_range > 0:
            body_ratio = abs(current_close - current_open) / candle_range * 100
            open_position = (current_open - current_low) / candle_range * 100
            close_position = (current_close - current_low) / candle_range * 100
        else:
            body_ratio, open_position, close_position = 0, 100, 0

        avg_volume = float(volume.tail(11).iloc[:-1].mean()) if len(volume.tail(11)) > 1 else 0
        volume_ok = avg_volume > 0 and current_volume > avg_volume * 0.9

        # Kriteria asli BSJP dipertahankan.
        bsjp = (
            bullish_candle and body_ratio >= 60 and open_position <= 10
            and close_position >= 90 and volume_ok
            and 35 <= current_rsi <= 75 and ema20.iloc[-1] > ema50.iloc[-1]
        )
        # Kriteria asli MACD dipertahankan.
        macd_setup = (current_macd <= -40 or golden_cross) and current_stoch <= 5

        if bsjp:
            signal_name = "BSJP"
            note = "Memenuhi kriteria BSJP."
        elif macd_setup:
            signal_name = "MACD"
            note = "Memenuhi kriteria MACD / Golden Cross."
        else:
            signal_name = "BELUM ADA"
            note = "Belum memenuhi kriteria BSJP atau MACD; data harga tetap ditampilkan."

        base.update({
            "Trend": "NAIK" if ema20.iloc[-1] > ema50.iloc[-1] else "TURUN",
            "RSI": round(current_rsi, 2),
            "Stoch RSI": round(current_stoch, 2),
            "MACD": round(current_macd, 2),
            "Signal": signal_name,
            "Keterangan": note,
        })
        return base
    except Exception as exc:
        return {
            "Kode Saham": ticker.replace(".JK", ""),
            "Harga": round(float(df["Close"].dropna().iloc[-1]), 2) if "Close" in df and not df["Close"].dropna().empty else None,
            "Trend": "-", "RSI": None, "Stoch RSI": None, "MACD": None,
            "Signal": "GAGAL ANALISIS", "Keterangan": str(exc)[:140]
        }


def run_public_screening(limit=15):
    """Screening publik berdasarkan rumus BSJP/MACD yang sudah ada di file ini."""
    tickers = load_public_tickers()
    if not tickers:
        return pd.DataFrame(), {"checked": 0, "downloaded": 0, "errors": 0, "reason": "File idx_tickers.csv tidak ditemukan, kosong, atau format kolom tidak terbaca."}

    selected_tickers = tickers[:max(1, int(limit))]
    results = []
    downloaded = 0
    errors = 0
    progress = st.progress(0, text="Menyiapkan daftar saham...")
    for index, ticker in enumerate(selected_tickers):
        df = download_price(ticker)
        if df is None or df.empty:
            errors += 1
        else:
            downloaded += 1
            result = calculate_public_signals(ticker, df)
            if result:
                results.append(result)
        progress.progress((index + 1) / len(selected_tickers), text=f"Memeriksa {ticker} ({index + 1}/{len(selected_tickers)})")
    progress.empty()
    return pd.DataFrame(results), {"checked": len(selected_tickers), "downloaded": downloaded, "errors": errors, "reason": None}



def style_modern_stock_table(data):
    """Tampilan tabel saham modern; hanya mengubah visual, bukan isi/hasil analisis."""
    styled = data.style

    styled = styled.set_table_styles([
        {
            "selector": "th",
            "props": [
                ("background-color", "#12304a"),
                ("color", "#70e1ff"),
                ("font-weight", "800"),
                ("font-size", "12px"),
                ("text-transform", "uppercase"),
                ("letter-spacing", "0.4px"),
                ("border-bottom", "2px solid #20bfe8"),
                ("padding", "12px 10px"),
                ("text-align", "center"),
            ],
        },
        {
            "selector": "td",
            "props": [
                ("color", "#e7f1ff"),
                ("font-size", "13px"),
                ("padding", "11px 10px"),
                ("border-bottom", "1px solid rgba(125,170,210,.13)"),
                ("white-space", "nowrap"),
            ],
        },
        {
            "selector": "tbody tr:nth-child(odd) td",
            "props": [("background-color", "#10243a")],
        },
        {
            "selector": "tbody tr:nth-child(even) td",
            "props": [("background-color", "#0b1b2d")],
        },
        {
            "selector": "tbody tr:hover td",
            "props": [("background-color", "#173d59"), ("color", "#ffffff")],
        },
        {
            "selector": "table",
            "props": [
                ("border-collapse", "separate"),
                ("border-spacing", "0"),
                ("border", "1px solid rgba(90,180,225,.22)"),
                ("border-radius", "10px"),
                ("overflow", "hidden"),
            ],
        },
    ])

    def color_status(value):
        value = str(value).strip().upper()
        if value in {"NAIK", "BUY", "BSJP", "MACD", "GOLDEN CROSS", "BULLISH"}:
            return "background-color:#123f38;color:#48e0ad;font-weight:800;border-radius:5px;"
        if value in {"TURUN", "SELL", "BEARISH"}:
            return "background-color:#492631;color:#ff8295;font-weight:800;border-radius:5px;"
        if value in {"BELUM ADA", "DATA BELUM CUKUP", "-", "HOLD"}:
            return "background-color:#3a3440;color:#e5c7ff;font-weight:700;"
        return ""

    for col in ["Trend", "Signal", "MACD", "Arah", "Status"]:
        if col in data.columns:
            styled = styled.map(color_status, subset=[col])

    for col in ["Kode", "Kode Saham", "Ticker"]:
        if col in data.columns:
            styled = styled.set_properties(
                subset=[col],
                **{"color": "#55dfff", "font-weight": "850", "letter-spacing": ".3px"}
            )

    for col in ["Harga", "Price", "Close"]:
        if col in data.columns:
            styled = styled.set_properties(
                subset=[col],
                **{"color": "#ffffff", "font-weight": "750"}
            )

    for col in ["RSI", "Stoch RSI", "StochRSI"]:
        if col in data.columns:
            def indicator_color(value):
                try:
                    number = float(value)
                except (TypeError, ValueError):
                    return ""
                if number >= 70:
                    return "color:#ff8797;font-weight:750;"
                if number <= 30:
                    return "color:#4be0b0;font-weight:750;"
                return "color:#f4d27a;font-weight:700;"
            styled = styled.map(indicator_color, subset=[col])

    if "Confidence" in data.columns:
        def confidence_color(value):
            try:
                number = float(value)
            except (TypeError, ValueError):
                return ""
            if number >= 5:
                return "background-color:#124638;color:#6af0bd;font-weight:850;"
            if number >= 3:
                return "background-color:#3e3a20;color:#ffe18a;font-weight:800;"
            return "color:#c5d3e4;"
        styled = styled.map(confidence_color, subset=["Confidence"])

    # Format angka secara aman: beberapa kolom indikator (terutama MACD)
    # kadang berisi teks seperti BUY/SELL atau nilai kosong.
    def safe_number_format(value, decimals=2):
        try:
            if pd.isna(value):
                return "-"
        except (TypeError, ValueError):
            pass
        try:
            number = float(value)
            if not pd.notna(number):
                return "-"
            return f"{number:,.{decimals}f}"
        except (TypeError, ValueError, OverflowError):
            return str(value)

    safe_formats = {
        col: (lambda value: safe_number_format(value, 2))
        for col in [
            "Harga", "Price", "Close", "RSI", "Stoch RSI", "StochRSI",
            "MACD", "MACD_Line", "TP", "SL"
        ]
        if col in data.columns
    }
    if "Volume" in data.columns:
        safe_formats["Volume"] = lambda value: safe_number_format(value, 0)
    if safe_formats:
        styled = styled.format(safe_formats, na_rep="-")

    return styled

def show_signal_preview():
    render_html("""
    <div class="section-title">⚡ Preview Signal Trading</div>
    <div class="section-subtitle">Screening otomatis berdasarkan indikator teknikal BSJP dan MACD.</div>
    """)

    if st.button("🔎 MULAI SCREENING SAHAM", key="public_screening_button", use_container_width=True, type="primary"):
        with st.spinner("Mengambil data Yahoo Finance dan menganalisis saham..."):
            result, stats = run_public_screening(limit=15)
        st.session_state["public_signal_preview"] = result
        st.session_state["public_signal_stats"] = stats

    result = st.session_state.get("public_signal_preview", pd.DataFrame())
    stats = st.session_state.get("public_signal_stats", {})

    if stats:
        signal_count = int(result["Signal"].isin(["BSJP", "MACD"]).sum()) if not result.empty and "Signal" in result.columns else 0
        c1, c2, c3 = st.columns(3)
        c1.metric("Ticker diperiksa", stats.get("checked", 0))
        c2.metric("Data berhasil", stats.get("downloaded", 0))
        c3.metric("Saham bersinyal", signal_count)

        if stats.get("reason"):
            st.error(stats["reason"])
        elif stats.get("downloaded", 0) == 0:
            st.warning("Yahoo Finance belum mengirim data untuk ticker yang diperiksa. Coba lagi beberapa saat, dan pastikan koneksi Streamlit Cloud tidak dibatasi.")
        elif result.empty:
            st.warning("Data harga berhasil diambil, tetapi belum ada baris yang dapat dianalisis. Periksa format OHLCV dari Yahoo Finance.")
        else:
            if signal_count:
                st.success(f"Ditemukan {signal_count} saham yang memenuhi kriteria BSJP/MACD. Seluruh data saham yang berhasil diambil tetap ditampilkan di bawah.")
            else:
                st.info("Belum ada saham yang memenuhi kriteria BSJP/MACD. Namun, harga dan indikator seluruh saham tetap ditampilkan agar Anda bisa memantau 15 ticker tersebut.")
            preferred = ["Kode Saham", "Tanggal", "Harga", "Trend", "RSI", "Stoch RSI", "MACD", "Volume", "Signal", "Keterangan"]
            visible = [col for col in preferred if col in result.columns]
            display_df = result[visible].copy()
            st.dataframe(style_modern_stock_table(display_df), use_container_width=True, hide_index=True)
    else:
        st.info("Tekan tombol MULAI SCREENING SAHAM untuk menjalankan pemeriksaan maksimal 15 ticker.")

    st.caption("Preview publik memeriksa maksimal 15 ticker dari idx_tickers.csv. Data Yahoo Finance dapat terlambat dan sinyal bukan rekomendasi transaksi.")


@st.cache_data(ttl=1800, show_spinner=False)
def get_ihsg_data():
    """Ambil OHLCV IHSG untuk chart candlestick."""
    try:
        df = yf.download(
            "^JKSE", period="6mo", interval="1d",
            progress=False, auto_adjust=False, threads=False
        )
        if df is None or df.empty:
            return pd.DataFrame()
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        needed = ["Open", "High", "Low", "Close", "Volume"]
        if not all(c in df.columns for c in needed):
            return pd.DataFrame()
        df = df[needed].copy()
        for col in needed:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.dropna(subset=["Open", "High", "Low", "Close"])
        df.index = pd.to_datetime(df.index)
        df["MA20"] = df["Close"].rolling(20).mean()
        df["MA50"] = df["Close"].rolling(50).mean()
        return df
    except Exception:
        return pd.DataFrame()


def show_ihsg():
    render_html("""
    <div class="section-title">📈 IHSG MARKET OVERVIEW</div>
    <div class="section-subtitle">Candlestick harian, MA20, MA50, dan volume perdagangan.</div>
    """)
    df = get_ihsg_data()
    if df.empty:
        st.info("Data IHSG belum dapat dimuat. Periksa koneksi atau coba beberapa saat lagi.")
        return

    close = df["Close"].dropna()
    if close.empty:
        st.info("Data penutupan IHSG belum tersedia.")
        return
    last_price = float(close.iloc[-1])
    prev_price = float(close.iloc[-2]) if len(close) > 1 else last_price
    change = last_price - prev_price
    change_pct = (change / prev_price * 100) if prev_price else 0
    high_low = df.iloc[-1]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("IHSG Terakhir", f"{last_price:,.2f}", f"{change_pct:+.2f}%")
    c2.metric("Perubahan Poin", f"{change:+,.2f}")
    c3.metric("High Hari Ini", f"{float(high_low['High']):,.2f}")
    c4.metric("Low Hari Ini", f"{float(high_low['Low']):,.2f}")

    chart_data = df.tail(120).copy().reset_index()
    chart_data.rename(columns={chart_data.columns[0]: "Tanggal"}, inplace=True)
    chart_data["Arah"] = chart_data.apply(
        lambda r: "Naik" if r["Close"] >= r["Open"] else "Turun", axis=1
    )
    base = alt.Chart(chart_data).encode(
        x=alt.X("Tanggal:T", title=None, axis=alt.Axis(format="%d %b", labelAngle=-35)),
        tooltip=[
            alt.Tooltip("Tanggal:T", title="Tanggal", format="%d %b %Y"),
            alt.Tooltip("Open:Q", title="Open", format=",.2f"),
            alt.Tooltip("High:Q", title="High", format=",.2f"),
            alt.Tooltip("Low:Q", title="Low", format=",.2f"),
            alt.Tooltip("Close:Q", title="Close", format=",.2f"),
            alt.Tooltip("Volume:Q", title="Volume", format=",.0f")
        ]
    )
    wick = base.mark_rule().encode(
        y=alt.Y("Low:Q", title="IHSG", scale=alt.Scale(zero=False)),
        y2="High:Q",
        color=alt.Color("Arah:N", scale=alt.Scale(domain=["Naik", "Turun"], range=["#20d6a2", "#ff647c"]), legend=None)
    )
    body = base.mark_bar(size=7).encode(
        y="Open:Q", y2="Close:Q",
        color=alt.Color("Arah:N", scale=alt.Scale(domain=["Naik", "Turun"], range=["#20d6a2", "#ff647c"]), legend=None)
    )
    ma20 = base.transform_filter("isValid(datum.MA20)").mark_line(color="#ffd166", strokeWidth=1.8).encode(y=alt.Y("MA20:Q", title="IHSG"))
    ma50 = base.transform_filter("isValid(datum.MA50)").mark_line(color="#54a8ff", strokeWidth=1.8).encode(y="MA50:Q")
    price_chart = alt.layer(wick, body, ma20, ma50).properties(
        height=330,
        title=alt.TitleParams(text="IHSG — Daily Candlestick", color="#eaf2ff", anchor="start", fontSize=16)
    )
    volume_chart = alt.Chart(chart_data).mark_bar(opacity=0.75).encode(
        x=alt.X("Tanggal:T", title="Tanggal", axis=alt.Axis(format="%d %b", labelAngle=-35)),
        y=alt.Y("Volume:Q", title="Volume", axis=alt.Axis(format="~s")),
        color=alt.Color("Arah:N", scale=alt.Scale(domain=["Naik", "Turun"], range=["#20d6a2", "#ff647c"]), legend=None),
        tooltip=[alt.Tooltip("Tanggal:T", format="%d %b %Y"), alt.Tooltip("Volume:Q", format=",.0f")]
    ).properties(height=90)
    final_chart = alt.vconcat(price_chart, volume_chart).resolve_scale(x="shared").configure_view(
        strokeOpacity=0
    ).configure_axis(
        labelColor="#9fb1c5", titleColor="#c9d7e8",
        gridColor="rgba(150,175,205,0.12)", domainColor="rgba(150,175,205,0.22)"
    )
    st.altair_chart(final_chart, use_container_width=True)
    st.caption(f"Tanggal data terakhir: {df.index[-1].strftime('%d-%m-%Y')} · 🟢 Naik · 🔴 Turun · 🟡 MA20 · 🔵 MA50 · Sumber: Yahoo Finance (dapat terlambat).")


# ============================================================
# PREVIEW HASIL STOCK SCANNER (TIDAK MENGUBAH LOGIKA SCANNER)
# ============================================================
def _find_scanner_dataframe():
    """Baca hasil scanner jika tersedia di session atau CSV bersama."""
    candidates = ["scanner_df", "stock_scanner_df", "df_scanner", "scanner_results"]
    for key in candidates:
        value = st.session_state.get(key)
        if isinstance(value, pd.DataFrame) and not value.empty:
            return value.copy(), f"session_state['{key}']"
    paths = [ROOT_DIR / "scanner_results.csv", ROOT_DIR / "data" / "scanner_results.csv"]
    for path in paths:
        if path.is_file():
            try:
                data = pd.read_csv(path)
                if not data.empty:
                    return data, path.name
            except Exception:
                pass
    return pd.DataFrame(), None


def show_scanner_previews():
    st.markdown("## 📡 Preview Stock Scanner")
    st.caption("Menampilkan maksimal 3 saham per kategori dari hasil scanner asli.")
    df, source = _find_scanner_dataframe()
    if df.empty:
        st.warning(
            "Data dari Stock Scanner utama belum terhubung ke halaman ini. "
            "Dashboard tidak akan membuat data pengganti agar hasilnya tidak berbeda "
            "dari scanner asli. Tambahkan satu baris penyimpanan pada halaman scanner "
            "setelah DataFrame hasil akhir selesai dibuat: "
            "st.session_state['scanner_df'] = df_hasil.copy(). "
            "Ganti df_hasil dengan nama variabel DataFrame final di halaman scanner."
        )
        st.caption("Alternatif lintas sesi/deployment: simpan DataFrame final ke scanner_results.csv di folder utama aplikasi.")
        return

    def show_table(title, data, columns, empty_text):
        st.markdown(f"### {title}")
        if data.empty:
            st.info(empty_text)
            return
        view = data.copy()
        if "Kode" in view.columns:
            view["Kode"] = view["Kode"].astype(str).str.replace(".JK", "", regex=False)
        available = [c for c in columns if c in view.columns]
        if not available:
            available = list(view.columns[:8])
        st.dataframe(style_modern_stock_table(view[available].head(3)), use_container_width=True, hide_index=True)

    if "BSJP" in df.columns:
        bsjp = df[df["BSJP"].fillna(False).astype(bool)]
    else:
        bsjp = pd.DataFrame()
    show_table("🚀 BSJP PRO SIGNAL", bsjp, ["Kode", "Harga", "Trend", "RSI", "TP", "SL"], "Belum ada BSJP hari ini.")

    if {"Signal", "Confidence"}.issubset(df.columns):
        buy_mask = df["Signal"].astype(str).eq("BUY")
        if "BUY_Filter" in df.columns:
            buy_mask = buy_mask | df["BUY_Filter"].fillna(False).astype(bool)
        confidence = pd.to_numeric(df["Confidence"], errors="coerce")
        buy = df[buy_mask & (confidence >= 3)].copy()
        buy["Confidence"] = pd.to_numeric(buy["Confidence"], errors="coerce")
        if "RSI" in buy.columns:
            buy["RSI"] = pd.to_numeric(buy["RSI"], errors="coerce")
            buy = buy.sort_values(["Confidence", "RSI"], ascending=[False, True])
        else:
            buy = buy.sort_values("Confidence", ascending=False)
    else:
        buy = pd.DataFrame()
    show_table("🔥 ANALYTIC BUY — Ranking Terkuat", buy, ["Kode", "Harga", "Trend", "Zone", "Candle", "RSI", "TP", "SL", "Confidence"], "Belum ada BUY signal kuat hari ini.")

    required = {"MACD_Line", "MACD", "StochRSI", "Confidence"}
    if required.issubset(df.columns):
        macd_line = pd.to_numeric(df["MACD_Line"], errors="coerce")
        stoch = pd.to_numeric(df["StochRSI"], errors="coerce")
        macd_mask = (macd_line <= -40) | df["MACD"].astype(str).eq("Golden Cross")
        macd = df[macd_mask & (stoch <= 5)].copy()
        macd["Confidence"] = pd.to_numeric(macd["Confidence"], errors="coerce")
        macd["StochRSI"] = pd.to_numeric(macd["StochRSI"], errors="coerce")
        macd = macd.sort_values(["Confidence", "StochRSI"], ascending=[False, True])
    else:
        macd = pd.DataFrame()
    show_table("⚡ ANALYTIC MACD / GOLDEN CROSS", macd, ["Kode", "Harga", "MACD_Line", "MACD", "StochRSI", "RSI", "Trend", "TP", "SL", "Confidence"], "Belum ada saham sesuai filter hari ini.")
    st.caption(f"Sumber data preview: {source}. Maksimal 3 baris per tabel.")


def show_home():
    col1, col2 = st.columns(
        [1.35, 0.85],
        gap="large"
    )

    with col1:
        render_html("""
        <div style="padding-top:25px;">
            <div class="hero-title">
                Trading Lebih Terarah.<br>
                Analisis Lebih <span>Cerdas.</span>
            </div>

            <div class="hero-sub">
                Platform analisis saham yang membantu trader
                menemukan peluang, membaca momentum pasar,
                dan mengambil keputusan trading secara lebih
                terstruktur dengan dukungan teknologi AI.
            </div>

            <div class="pill-row">
                <div class="pill">MARKET ANALYSIS</div>
                <div class="pill">TRADING EDUCATION</div>
                <div class="pill">AI TECHNOLOGY</div>
                <div class="pill">COMMUNITY</div>
            </div>
        </div>
        """)

        st.write("")
        login_button("login_home")

    with col2:
        render_html("""
        <div class="hero-panel">
            <div style="
                font-size:45px;
                margin-bottom:12px;
            ">
                🚀
            </div>

            <h2>SALVA N FRIENDS</h2>

            <p>
                Smart Trading Ecosystem
                untuk membantu perjalanan trading
                menjadi lebih terarah, terukur,
                dan berbasis analisis.
            </p>

            <div style="
                margin-top:20px;
                color:#50dcff;
                font-size:12px;
                font-weight:800;
                letter-spacing:1px;
            ">
                ANALYZE • LEARN • GROW
            </div>
        </div>
        """)

    render_html("""
    <div class="section-title">
        Ekosistem SALVA N FRIENDS
    </div>

    <div class="section-subtitle">
        Satu ekosistem untuk mendukung aktivitas
        dan pembelajaran trading.
    </div>
    """)

    stats = st.columns(4)

    stat_data = [
        ("01", "Market Analysis"),
        ("02", "Trading Signal"),
        ("03", "Education"),
        ("04", "Community"),
    ]

    for col, (number, label) in zip(stats, stat_data):
        with col:
            render_html(f"""
            <div class="stat-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value">{number}</div>
            </div>
            """)

    render_html("""
    <div class="section-title">
        Fitur dalam Ekosistem Kami
    </div>

    <div class="section-subtitle">
        Berbagai fasilitas untuk mendukung proses analisis
        dan pengembangan kemampuan trading.
    </div>
    """)

    features = [
        (
            "📊",
            "Market Analysis",
            "Pantau kondisi pasar dan pergerakan saham untuk membantu analisis."
        ),
        (
            "🎓",
            "Trading Education",
            "Kembangkan pengetahuan dan pemahaman mengenai strategi trading."
        ),
        (
            "⚡",
            "Signal Trading",
            "Temukan kandidat saham berdasarkan kriteria dan indikator teknikal."
        ),
        (
            "👥",
            "Community",
            "Bangun koneksi dan bertukar pengalaman bersama komunitas trader."
        ),
        (
            "🤖",
            "AI Technology",
            "Manfaatkan teknologi AI untuk membantu memahami data dan informasi saham."
        ),
        (
            "📈",
            "Stock Scanner",
            "Bantu proses pencarian saham berdasarkan parameter screening."
        ),
    ]

    feature_cols = st.columns(3)

    for index, (icon, title, description) in enumerate(features):
        with feature_cols[index % 3]:
            render_html(f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <h3>{title}</h3>
                <p>{description}</p>
            </div>
            """)

    render_html("""
    <div class="cta-box">
        <h2>Mulai Perjalanan Trading Anda</h2>

        <p>
            Masuk ke dalam ekosistem SALVA N FRIENDS
            dan manfaatkan fitur analisis yang tersedia.
        </p>
    </div>
    """)

    login_button("login_dashboard")


def show_dashboard():
    st.title("📊 Dashboard Market")

    st.caption(
        "Ringkasan kondisi pasar dan preview analisis saham."
    )

    show_ihsg()
    st.divider()
    show_scanner_previews()
    st.divider()
    show_signal_preview()


@st.cache_data(ttl=1800, show_spinner=False)
def get_stock_fundamentals(ticker):
    """Ambil harga pasar dan data fundamental saham dari Yahoo Finance."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.get_info() if hasattr(stock, "get_info") else stock.info
        info = info or {}

        def number(*keys):
            for key in keys:
                value = info.get(key)
                try:
                    value = float(value)
                    if pd.notna(value) and value > 0:
                        return value
                except (TypeError, ValueError):
                    pass
            return None

        price = number("currentPrice", "regularMarketPrice", "previousClose")
        if not price:
            hist = stock.history(period="5d", auto_adjust=False)
            if hist is not None and not hist.empty and "Close" in hist:
                close = pd.to_numeric(hist["Close"], errors="coerce").dropna()
                if not close.empty:
                    price = float(close.iloc[-1])

        eps = number("trailingEps", "forwardEps")
        bvps = number("bookValue")
        shares = number("sharesOutstanding", "impliedSharesOutstanding")
        fcf = number("freeCashflow")
        dividend = number("dividendRate", "trailingAnnualDividendRate")
        growth = None
        for key in ("earningsGrowth", "earningsQuarterlyGrowth"):
            try:
                raw = float(info.get(key))
                if pd.notna(raw) and raw > 0:
                    growth = raw * 100 if raw <= 1 else raw
                    break
            except (TypeError, ValueError):
                continue

        return {
            "name": info.get("longName") or info.get("shortName") or ticker,
            "price": price,
            "currency": info.get("currency", "IDR"),
            "eps": eps,
            "bvps": bvps,
            "shares": shares,
            "fcf": fcf,
            "dividend": dividend,
            "growth": growth,
            "sector": info.get("sector") or "Tidak tersedia",
            "industry": info.get("industry") or "Tidak tersedia",
            "trailing_pe": number("trailingPE"),
            "price_to_book": number("priceToBook"),
            "source": "Yahoo Finance"
        }
    except Exception as exc:
        return {"error": str(exc)}


def show_fair_value_calculator():
    """Valuasi otomatis memakai data harga dan fundamental saham dari Yahoo Finance."""
    st.markdown("### 💎 Harga Wajar Saham")
    st.caption(
        "Pilih kode saham BEI. Harga pasar dan data fundamental akan diambil otomatis; "
        "Anda hanya perlu menentukan asumsi valuasi yang ingin digunakan."
    )

    available = load_public_tickers()
    choices = sorted({x.replace(".JK", "") for x in available})
    if not choices:
        choices = [
            "BBCA", "BBRI", "BMRI", "BBNI", "TLKM", "ASII",
            "ICBP", "INDF", "UNTR", "ANTM", "PTBA", "CPIN"
        ]

    c1, c2 = st.columns([2, 1])
    with c1:
        selected = st.selectbox(
            "Pilih saham",
            choices,
            index=choices.index("BBCA") if "BBCA" in choices else 0,
            key="auto_fair_value_ticker"
        )
    with c2:
        custom = st.text_input(
            "Atau masukkan kode lain",
            placeholder="Contoh: GOTO",
            key="custom_fair_value_ticker"
        ).strip().upper()

    ticker = (custom if custom else selected).replace(".JK", "") + ".JK"

    with st.spinner(f"Mengambil harga dan fundamental {ticker.replace('.JK', '')}..."):
        data = get_stock_fundamentals(ticker)

    if not data or data.get("error"):
        st.error(
            "Data saham belum berhasil diambil. Periksa kode saham atau coba beberapa saat lagi."
        )
        return

    price = data.get("price")
    if not price:
        st.warning("Harga pasar terbaru belum tersedia dari sumber data.")
    else:
        st.markdown(f"**{data['name']} ({ticker.replace('.JK', '')})**")
        p1, p2, p3 = st.columns(3)
        p1.metric("Harga Pasar Terakhir", f"Rp {price:,.0f}")
        p2.metric("Sektor", data.get("sector") or "-")
        p3.metric("Industri", data.get("industry") or "-")
        q1, q2 = st.columns(2)
        q1.metric(
            "PER Pasar (referensi)",
            f"{data['trailing_pe']:.2f}x" if data.get("trailing_pe") else "N/A"
        )
        q2.metric(
            "PBV Pasar (referensi)",
            f"{data['price_to_book']:.2f}x" if data.get("price_to_book") else "N/A"
        )

    st.caption(
        f"Data bersumber dari {data.get('source', 'Yahoo Finance')}. "
        "Harga dapat tertunda dan ketersediaan fundamental bergantung pada data emiten."
    )

    # Empat metode valuasi ditampilkan terpisah agar pengguna dapat
    # membandingkan hasilnya tanpa harus memilih satu metode saja.
    # Dividend Yield tetap dipertahankan sebagai metode tambahan dari versi lama.
    def render_valuation_result(method_key, fair_price, formula, notes):
        st.divider()
        if fair_price is not None and pd.notna(fair_price) and fair_price > 0:
            mos = st.slider(
                "Margin of Safety (%)",
                min_value=0, max_value=50, value=20, step=5,
                key=f"auto_fair_value_mos_{method_key}"
            )
            buy_below = fair_price * (1 - mos / 100)
            r1, r2, r3 = st.columns(3)
            r1.metric("ESTIMASI HARGA WAJAR", f"Rp {fair_price:,.0f}")
            r2.metric(f"Harga dengan MoS {mos}%", f"Rp {buy_below:,.0f}")
            if price and price > 0:
                upside = (fair_price / price - 1) * 100
                r3.metric("Potensi ke Harga Wajar", f"{upside:+.2f}%")
                if price < buy_below:
                    st.success("Harga pasar berada di bawah batas Margin of Safety.")
                elif price <= fair_price:
                    st.info("Harga pasar berada di bawah atau sama dengan estimasi harga wajar.")
                else:
                    st.warning("Harga pasar berada di atas estimasi harga wajar.")
            st.caption(f"Dasar perhitungan: {formula}.")
            for note in notes:
                st.caption(f"Catatan: {note}")
        else:
            st.info("Estimasi metode ini belum dapat dihitung karena data fundamental belum memadai.")

    tab_per, tab_pbv, tab_peg, tab_dcf, tab_dividend = st.tabs(
        [
            "📊 PER",
            "🏦 PBV",
            "🚀 PEG",
            "💰 DCF",
            "💵 Dividend Yield (tambahan)"
        ]
    )

    with tab_per:
        st.markdown("#### PER — Price to Earnings Ratio")
        st.caption("Cocok untuk perusahaan yang mencetak laba bersih positif.")
        eps = data.get("eps")
        fair_price = None
        formula = ""
        notes = []
        if eps is None or eps <= 0:
            st.warning("EPS positif tidak tersedia. Metode PER tidak dapat dihitung untuk saham ini.")
        else:
            a, b = st.columns(2)
            a.metric("EPS otomatis", f"Rp {eps:,.2f}")
            fair_per = b.number_input(
                "PER wajar industri / historis (kali)",
                min_value=0.1, max_value=100.0, value=15.0, step=0.5,
                key="auto_fair_per"
            )
            fair_price = eps * fair_per
            formula = f"EPS Rp {eps:,.2f} × PER wajar {fair_per:.2f} kali"
            notes.append("PER wajar adalah asumsi pengguna; bandingkan dengan rata-rata industri atau historis saham.")
        render_valuation_result("per", fair_price, formula, notes)

    with tab_pbv:
        st.markdown("#### PBV — Price to Book Value")
        st.caption("Dapat digunakan untuk sektor berbasis aset seperti perbankan dan properti.")
        bvps = data.get("bvps")
        fair_price = None
        formula = ""
        notes = []
        if bvps is None or bvps <= 0:
            st.warning("BVPS positif tidak tersedia. Metode PBV tidak dapat dihitung untuk saham ini.")
        else:
            a, b = st.columns(2)
            a.metric("BVPS otomatis", f"Rp {bvps:,.2f}")
            fair_pbv = b.number_input(
                "PBV wajar industri / historis (kali)",
                min_value=0.1, max_value=30.0, value=1.5, step=0.1,
                key="auto_fair_pbv"
            )
            fair_price = bvps * fair_pbv
            formula = f"BVPS Rp {bvps:,.2f} × PBV wajar {fair_pbv:.2f} kali"
            notes.append("PBV wajar merupakan asumsi pengguna; bandingkan dengan industri atau PBV band historis.")
        render_valuation_result("pbv", fair_price, formula, notes)

    with tab_peg:
        st.markdown("#### PEG — Price/Earnings to Growth")
        st.caption("Menghubungkan valuasi PER dengan pertumbuhan laba.")
        eps = data.get("eps")
        growth = data.get("growth")
        fair_price = None
        formula = ""
        notes = []
        if eps is None or growth is None or eps <= 0 or growth <= 0:
            st.warning("EPS positif atau data pertumbuhan laba belum tersedia dari sumber data.")
        else:
            a, b = st.columns(2)
            a.metric("EPS otomatis", f"Rp {eps:,.2f}")
            b.metric("Pertumbuhan laba dari data penyedia", f"{growth:.2f}%")
            target_peg = st.number_input(
                "PEG acuan", min_value=0.1, max_value=5.0,
                value=1.0, step=0.1, key="auto_target_peg"
            )
            fair_per = growth * target_peg
            fair_price = eps * fair_per
            formula = (
                f"EPS Rp {eps:,.2f} × PER indikatif {fair_per:.2f} kali "
                f"(pertumbuhan {growth:.2f}% × PEG {target_peg:.2f})"
            )
            notes.append("PEG di bawah 1 sering dianggap relatif murah, bukan aturan mutlak. Verifikasi pertumbuhan EPS tahunan dari laporan keuangan.")
        render_valuation_result("peg", fair_price, formula, notes)

    with tab_dcf:
        st.markdown("#### DCF — Discounted Cash Flow")
        st.caption("Estimasi sederhana berdasarkan FCF dan tingkat diskonto.")
        fcf = data.get("fcf")
        shares = data.get("shares")
        fair_price = None
        formula = ""
        notes = []
        if fcf is None or shares is None or fcf <= 0 or shares <= 0:
            st.warning("Free Cash Flow positif atau jumlah saham beredar belum tersedia.")
        else:
            fcf_per_share = fcf / shares
            a, b = st.columns(2)
            a.metric("FCF per saham (otomatis)", f"Rp {fcf_per_share:,.2f}")
            with b:
                discount = st.number_input(
                    "Tingkat diskonto (%)", min_value=1.0, max_value=40.0,
                    value=12.0, step=0.5, key="auto_dcf_discount"
                )
            growth_rate = st.number_input(
                "Pertumbuhan FCF jangka panjang (%)",
                min_value=0.0, max_value=discount - 0.5,
                value=min(3.0, discount - 0.5), step=0.5,
                key="auto_dcf_growth"
            )
            fair_price = fcf_per_share * (1 + growth_rate / 100) / (
                (discount - growth_rate) / 100
            )
            formula = (
                f"FCF per saham Rp {fcf_per_share:,.2f} × (1+g) ÷ (r-g), "
                f"r={discount:.1f}% dan g={growth_rate:.1f}%"
            )
            notes.append("Model Gordon Growth satu tahap ini adalah pendekatan DCF sederhana, bukan proyeksi arus kas multi-tahun penuh.")
        render_valuation_result("dcf", fair_price, formula, notes)

    # Metode lama tidak dihapus agar fitur yang sudah ada tetap tersedia.
    with tab_dividend:
        st.markdown("#### Dividend Yield")
        st.caption("Metode tambahan untuk saham yang rutin membagikan dividen.")
        dividend = data.get("dividend")
        fair_price = None
        formula = ""
        notes = []
        if dividend is None or dividend <= 0:
            st.warning("Data dividen tahunan belum tersedia atau emiten tidak membagikan dividen.")
        else:
            a, b = st.columns(2)
            a.metric("Dividen tahunan per saham", f"Rp {dividend:,.2f}")
            target_yield = b.number_input(
                "Dividend yield target (%)", min_value=0.1, max_value=30.0,
                value=5.0, step=0.25, key="auto_dividend_yield"
            )
            fair_price = dividend / (target_yield / 100)
            formula = f"Dividen tahunan Rp {dividend:,.2f} ÷ target yield {target_yield:.2f}%"
            notes.append("Asumsi dividen dianggap berulang; dividen masa depan tidak dijamin.")
        render_valuation_result("dividend", fair_price, formula, notes)

    st.warning(
        "Hasil merupakan estimasi, bukan rekomendasi beli/jual. Data Yahoo Finance "
        "dapat tidak lengkap atau terlambat. Verifikasi EPS, BVPS, FCF, dividen, "
        "jumlah saham, dan asumsi valuasi melalui laporan keuangan terbaru serta "
        "bandingkan dengan emiten sejenis."
    )

def show_average_down_calculator():
    """Kalkulator average down untuk transaksi saham di Bursa Efek Indonesia."""
    st.markdown("### 🧮 Kalkulator Average Down")
    st.caption(
        "Hitung harga rata-rata baru setelah menambah posisi. "
        "1 lot saham BEI = 100 lembar."
    )

    ticker = st.text_input(
        "Kode saham (opsional)",
        placeholder="Contoh: BBRI",
        key="avg_down_ticker"
    ).strip().upper()

    st.markdown("**Posisi saham saat ini**")
    c1, c2 = st.columns(2)
    with c1:
        old_lots = st.number_input(
            "Jumlah lot saat ini",
            min_value=0,
            value=0,
            step=1,
            key="avg_down_old_lots"
        )
    with c2:
        old_avg = st.number_input(
            "Harga rata-rata saat ini (Rp)",
            min_value=0.0,
            value=0.0,
            step=1.0,
            key="avg_down_old_avg"
        )

    st.markdown("**Rencana pembelian tambahan**")
    c3, c4 = st.columns(2)
    with c3:
        add_lots = st.number_input(
            "Jumlah lot tambahan",
            min_value=0,
            value=0,
            step=1,
            key="avg_down_add_lots"
        )
    with c4:
        add_price = st.number_input(
            "Harga beli tambahan (Rp)",
            min_value=0.0,
            value=0.0,
            step=1.0,
            key="avg_down_add_price"
        )

    old_shares = int(old_lots) * 100
    add_shares = int(add_lots) * 100
    old_value = old_shares * float(old_avg)
    add_value = add_shares * float(add_price)
    total_shares = old_shares + add_shares
    total_lots = total_shares // 100
    total_capital = old_value + add_value
    new_average = total_capital / total_shares if total_shares else 0.0
    reduction = (
        (1 - new_average / old_avg) * 100
        if old_avg > 0 and total_shares > 0 else 0.0
    )

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Harga Rata-rata Baru", f"Rp {new_average:,.2f}")
    m2.metric("Total Saham", f"{total_shares:,} lembar")
    m3.metric("Total Lot", f"{total_lots:,} lot")

    n1, n2 = st.columns(2)
    n1.metric("Total Modal", f"Rp {total_capital:,.0f}")
    n2.metric("Penurunan Harga Rata-rata", f"{reduction:.2f}%")

    if total_shares == 0:
        st.info("Masukkan jumlah lot dan harga untuk melihat hasil perhitungan.")
    elif add_shares == 0:
        st.info("Isi jumlah lot tambahan untuk menghitung skenario average down.")
    elif old_shares == 0:
        st.info("Ini dihitung sebagai pembelian awal, bukan average down.")
    elif add_price >= old_avg:
        st.warning(
            "Harga pembelian tambahan tidak lebih rendah dari harga rata-rata lama. "
            "Rata-rata baru tidak akan turun."
        )
    else:
        st.success(
            f"Simulasi {ticker or 'saham'}: rata-rata berubah dari "
            f"Rp {old_avg:,.2f} menjadi Rp {new_average:,.2f}."
        )

    st.caption(
        "Perhitungan belum memasukkan fee beli/jual, pajak, atau biaya broker. "
        "Pastikan harga dan jumlah lot sesuai transaksi sebenarnya."
    )




def _money_metric(label, value):
    st.metric(label, f"Rp {value:,.0f}")


def show_position_sizing_calculator():
    st.markdown("#### 🎯 Position Sizing")
    st.caption("Menentukan jumlah lot berdasarkan batas risiko dan modal. 1 lot = 100 saham.")
    c1, c2 = st.columns(2)
    capital = c1.number_input("Total modal (Rp)", min_value=0.0, value=50_000_000.0, step=1_000_000.0, key="ps_capital")
    risk_pct = c2.number_input("Risiko maksimum per transaksi (%)", min_value=0.1, max_value=100.0, value=2.0, step=0.1, key="ps_risk")
    c3, c4 = st.columns(2)
    entry = c3.number_input("Harga entry (Rp)", min_value=0.0, value=1000.0, step=10.0, key="ps_entry")
    stop = c4.number_input("Harga stop loss (Rp)", min_value=0.0, value=950.0, step=10.0, key="ps_stop")
    fee_buy = st.number_input("Fee beli (%)", min_value=0.0, max_value=5.0, value=0.15, step=0.01, key="ps_fee")
    if entry > stop > 0 and capital > 0:
        risk_budget = capital * risk_pct / 100
        risk_per_share = entry - stop
        lot_risk = risk_per_share * 100 + entry * 100 * fee_buy / 100
        lots_risk = int(risk_budget // lot_risk) if lot_risk > 0 else 0
        lots_capital = int(capital // (entry * 100 * (1 + fee_buy / 100)))
        lots = max(0, min(lots_risk, lots_capital))
        shares = lots * 100
        cost = shares * entry * (1 + fee_buy / 100)
        potential_loss = shares * risk_per_share + shares * entry * fee_buy / 100
        a,b,c = st.columns(3)
        a.metric("Ukuran posisi", f"{lots:,} lot")
        b.metric("Nilai pembelian + fee", f"Rp {cost:,.0f}")
        c.metric("Risiko estimasi", f"Rp {potential_loss:,.0f}")
        st.caption("Estimasi belum memasukkan fee jual, slippage, gap harga, dan perubahan likuiditas. Jumlah lot dibulatkan ke bawah.")
    else:
        st.info("Harga entry harus lebih tinggi dari stop loss, dan modal harus lebih dari nol.")


def show_stop_take_calculator():
    st.markdown("#### 🛑 Stop Loss & Take Profit")
    entry = st.number_input("Harga beli / entry (Rp)", min_value=0.0, value=1000.0, step=10.0, key="st_entry")
    c1,c2,c3 = st.columns(3)
    stop_pct = c1.number_input("Stop loss (%)", min_value=0.1, max_value=99.0, value=5.0, step=0.5, key="st_sl")
    target_pct = c2.number_input("Target profit (%)", min_value=0.1, max_value=500.0, value=10.0, step=0.5, key="st_tp")
    lots = c3.number_input("Jumlah lot", min_value=0, value=10, step=1, key="st_lots")
    if entry > 0:
        sl = entry * (1-stop_pct/100)
        tp = entry * (1+target_pct/100)
        shares = int(lots)*100
        a,b,c = st.columns(3)
        a.metric("Harga Stop Loss", f"Rp {sl:,.2f}")
        b.metric("Harga Take Profit", f"Rp {tp:,.2f}")
        c.metric("Risk : Reward", f"1 : {target_pct/stop_pct:.2f}")
        d,e = st.columns(2)
        d.metric("Potensi rugi", f"Rp {shares*(entry-sl):,.0f}")
        e.metric("Potensi untung", f"Rp {shares*(tp-entry):,.0f}")
        st.caption("Belum memperhitungkan fee, pajak, slippage, dan kemungkinan harga eksekusi berbeda dari harga stop.")


def show_profit_loss_calculator():
    st.markdown("#### 💹 Profit & Loss (termasuk fee)")
    c1,c2 = st.columns(2)
    lots = c1.number_input("Jumlah lot", min_value=0, value=10, step=1, key="pl_lots")
    buy = c2.number_input("Harga beli rata-rata (Rp)", min_value=0.0, value=1000.0, step=10.0, key="pl_buy")
    c3,c4 = st.columns(2)
    sell = c3.number_input("Harga jual (Rp)", min_value=0.0, value=1100.0, step=10.0, key="pl_sell")
    fee_buy = c4.number_input("Fee beli (%)", min_value=0.0, max_value=5.0, value=0.15, step=0.01, key="pl_fee_buy")
    fee_sell = st.number_input("Fee jual (%)", min_value=0.0, max_value=5.0, value=0.25, step=0.01, key="pl_fee_sell")
    shares = int(lots)*100
    gross_buy = shares*buy
    gross_sell = shares*sell
    net_buy = gross_buy*(1+fee_buy/100)
    net_sell = gross_sell*(1-fee_sell/100)
    pnl = net_sell-net_buy
    if shares and buy > 0 and sell > 0:
        a,b,c = st.columns(3)
        a.metric("Modal termasuk fee", f"Rp {net_buy:,.0f}")
        b.metric("Hasil jual bersih", f"Rp {net_sell:,.0f}")
        c.metric("Profit / Loss", f"Rp {pnl:,.0f}", delta=f"{pnl/net_buy*100:+.2f}%")
        st.caption("Fee dapat berbeda antarbroker dan dapat berubah. Masukkan tarif sesuai broker Anda.")
    else:
        st.info("Masukkan jumlah lot serta harga beli dan jual lebih dari nol.")


def show_risk_reward_calculator():
    st.markdown("#### ⚖️ Risk Reward Ratio")
    c1,c2,c3 = st.columns(3)
    entry = c1.number_input("Harga entry (Rp)", min_value=0.0, value=1000.0, step=10.0, key="rr_entry")
    stop = c2.number_input("Stop loss (Rp)", min_value=0.0, value=950.0, step=10.0, key="rr_stop")
    target = c3.number_input("Target profit (Rp)", min_value=0.0, value=1100.0, step=10.0, key="rr_target")
    if entry > 0 and stop < entry and target > entry:
        risk = entry-stop
        reward = target-entry
        ratio = reward/risk
        a,b,c = st.columns(3)
        a.metric("Risiko per saham", f"Rp {risk:,.2f}")
        b.metric("Reward per saham", f"Rp {reward:,.2f}")
        c.metric("Risk : Reward", f"1 : {ratio:.2f}")
        st.info("Rasio ini membandingkan potensi hasil dengan risiko berdasarkan harga yang Anda masukkan; bukan jaminan probabilitas profit.")
    else:
        st.warning("Pastikan stop loss di bawah entry dan target profit di atas entry.")


def show_breakeven_calculator():
    st.markdown("#### 🧾 Break Even Point (BEP) Saham")
    c1,c2 = st.columns(2)
    lots = c1.number_input("Jumlah lot", min_value=1, value=10, step=1, key="bep_lots")
    buy = c2.number_input("Harga beli rata-rata (Rp)", min_value=0.01, value=1000.0, step=10.0, key="bep_buy")
    c3,c4 = st.columns(2)
    fee_buy = c3.number_input("Fee beli (%)", min_value=0.0, max_value=5.0, value=0.15, step=0.01, key="bep_fee_buy")
    fee_sell = c4.number_input("Fee jual (%)", min_value=0.0, max_value=5.0, value=0.25, step=0.01, key="bep_fee_sell")
    bep = buy*(1+fee_buy/100)/(1-fee_sell/100) if fee_sell < 100 else 0
    st.metric("Harga jual impas per saham", f"Rp {bep:,.2f}")
    st.caption(f"Estimasi BEP untuk {int(lots):,} lot. Belum termasuk pajak/biaya lain dan pembulatan fraksi harga BEI.")


def show_portfolio_calculator():
    st.markdown("#### 🧺 Alokasi Portofolio")
    c1,c2,c3 = st.columns(3)
    capital = c1.number_input("Total modal investasi (Rp)", min_value=0.0, value=100_000_000.0, step=1_000_000.0, key="pf_capital")
    allocation = c2.number_input("Target alokasi saham (%)", min_value=0.0, max_value=100.0, value=20.0, step=1.0, key="pf_pct")
    price = c3.number_input("Harga saham (Rp)", min_value=0.0, value=1000.0, step=10.0, key="pf_price")
    budget = capital*allocation/100
    lots = int(budget//(price*100)) if price > 0 else 0
    used = lots*100*price
    a,b,c = st.columns(3)
    a.metric("Anggaran untuk saham", f"Rp {budget:,.0f}")
    b.metric("Jumlah maksimal", f"{lots:,} lot")
    c.metric("Sisa anggaran", f"Rp {budget-used:,.0f}")
    st.caption("Simulasi satu saham berdasarkan persentase target. Belum memasukkan fee transaksi.")


def show_dividend_calculator():
    st.markdown("#### 💵 Kalkulator Dividen")
    c1,c2 = st.columns(2)
    lots = c1.number_input("Jumlah lot", min_value=0, value=100, step=1, key="div_lots")
    dps = c2.number_input("Dividen per saham (Rp)", min_value=0.0, value=100.0, step=1.0, key="div_dps")
    c3,c4 = st.columns(2)
    price = c3.number_input("Harga saham (Rp) untuk yield", min_value=0.0, value=2000.0, step=10.0, key="div_price")
    tax = c4.number_input("Pajak dividen (%) (opsional)", min_value=0.0, max_value=100.0, value=0.0, step=0.5, key="div_tax")
    shares = int(lots)*100
    gross = shares*dps
    net = gross*(1-tax/100)
    a,b,c = st.columns(3)
    a.metric("Dividen bruto", f"Rp {gross:,.0f}")
    b.metric("Estimasi dividen neto", f"Rp {net:,.0f}")
    c.metric("Dividend yield", f"{(dps/price*100 if price>0 else 0):.2f}%")
    st.caption("Pajak bergantung pada ketentuan yang berlaku dan kondisi investor; angka pajak dapat disesuaikan manual.")


def show_cagr_calculator():
    st.markdown("#### 📈 CAGR Investasi")
    c1,c2,c3 = st.columns(3)
    initial = c1.number_input("Nilai awal (Rp)", min_value=0.01, value=10_000_000.0, step=500_000.0, key="cagr_initial")
    final = c2.number_input("Nilai akhir (Rp)", min_value=0.0, value=15_000_000.0, step=500_000.0, key="cagr_final")
    years = c3.number_input("Periode (tahun)", min_value=0.1, max_value=100.0, value=3.0, step=0.5, key="cagr_years")
    if initial > 0 and final > 0 and years > 0:
        cagr = ((final/initial)**(1/years)-1)*100
        st.metric("CAGR tahunan", f"{cagr:+.2f}%")
        st.caption("CAGR adalah laju pertumbuhan majemuk tahunan; tidak menggambarkan volatilitas perjalanan nilai investasi.")
    else:
        st.info("Nilai awal, nilai akhir, dan periode harus lebih dari nol.")


def show_compound_calculator():
    st.markdown("#### 🔁 Simulasi Pertumbuhan Majemuk")
    c1,c2 = st.columns(2)
    principal = c1.number_input("Modal awal (Rp)", min_value=0.0, value=10_000_000.0, step=500_000.0, key="cmp_principal")
    rate = c2.number_input("Imbal hasil asumsi per tahun (%)", min_value=-99.0, max_value=500.0, value=10.0, step=0.5, key="cmp_rate")
    c3,c4 = st.columns(2)
    years = c3.number_input("Lama investasi (tahun)", min_value=1, max_value=100, value=10, step=1, key="cmp_years")
    frequency = c4.selectbox("Frekuensi penggandaan", [1,2,4,12,365], format_func=lambda x: {1:"Tahunan",2:"Semesteran",4:"Kuartalan",12:"Bulanan",365:"Harian"}[x], key="cmp_freq")
    result = principal*(1+rate/100/frequency)**(frequency*int(years)) if principal >= 0 else 0
    a,b = st.columns(2)
    a.metric("Nilai akhir simulasi", f"Rp {result:,.0f}")
    b.metric("Pertumbuhan", f"Rp {result-principal:,.0f}")
    st.caption("Simulasi matematis dengan imbal hasil tetap; hasil pasar saham nyata tidak tetap atau dijamin.")


def show_stock_split_calculator():
    st.markdown("#### ✂️ Stock Split / Reverse Split")
    c1,c2,c3 = st.columns(3)
    shares = c1.number_input("Jumlah saham sebelum aksi", min_value=1, value=1000, step=100, key="split_shares")
    price = c2.number_input("Harga sebelum aksi (Rp)", min_value=0.01, value=5000.0, step=10.0, key="split_price")
    ratio_new = c3.number_input("Jumlah saham baru", min_value=1, value=5, step=1, key="split_new")
    old_units = st.number_input("Untuk setiap berapa saham lama?", min_value=1, value=1, step=1, key="split_old")
    new_shares = shares*ratio_new/old_units
    theoretical_price = price*old_units/ratio_new
    a,b,c = st.columns(3)
    a.metric("Jumlah saham baru", f"{new_shares:,.0f} lembar")
    b.metric("Harga teoritis baru", f"Rp {theoretical_price:,.2f}")
    c.metric("Nilai posisi teoritis", f"Rp {new_shares*theoretical_price:,.0f}")
    st.caption("Contoh rasio 5:1 berarti setiap 1 saham lama menjadi 5 saham baru. Nilai teoritis mengabaikan pergerakan pasar dan penyesuaian lain.")


def show_right_issue_calculator():
    st.markdown("#### 🧾 Kalkulator Right Issue (HMETD)")
    c1,c2,c3 = st.columns(3)
    old_shares = c1.number_input("Saham lama yang dimiliki", min_value=0, value=1000, step=100, key="ri_old_shares")
    market = c2.number_input("Harga cum-right / teoritis sebelum RI (Rp)", min_value=0.01, value=1000.0, step=10.0, key="ri_market")
    rights = c3.number_input("Saham baru per saham lama", min_value=0.0, value=1.0, step=0.1, key="ri_ratio")
    subscription = st.number_input("Harga pelaksanaan RI (Rp)", min_value=0.0, value=700.0, step=10.0, key="ri_subscription")
    new_shares = old_shares*rights
    terp = ((old_shares*market)+(new_shares*subscription))/(old_shares+new_shares) if old_shares+new_shares > 0 else 0
    cash = new_shares*subscription
    a,b,c = st.columns(3)
    a.metric("Hak saham baru (estimasi)", f"{new_shares:,.0f} lembar")
    b.metric("Dana untuk menebus semua hak", f"Rp {cash:,.0f}")
    c.metric("TERP teoritis", f"Rp {terp:,.2f}")
    st.caption("Asumsi rasio dimasukkan sebagai jumlah saham baru per 1 saham lama. Periksa rasio resmi, jadwal, pembulatan, dan ketentuan emiten sebelum mengambil keputusan.")


def show_signal():
    st.title("🧮 Kalkulator Saham")
    st.caption("Kumpulan alat simulasi trading, manajemen risiko, valuasi, dan investasi. 1 lot saham BEI = 100 lembar.")

    group_trading, group_invest, group_action = st.tabs(["⚡ Trading & Risiko", "📊 Investasi", "🏢 Corporate Action"])
    with group_trading:
        t1,t2,t3,t4 = st.tabs([
            "Position Sizing", "Stop Loss & Take Profit",
            "Profit & Risiko", "Average Down"
        ])
        with t1:
            show_position_sizing_calculator()
        with t2:
            show_stop_take_calculator()
        with t3:
            p1,p2,p3 = st.tabs(["Profit & Loss", "Risk Reward", "Break Even Point"])
            with p1: show_profit_loss_calculator()
            with p2: show_risk_reward_calculator()
            with p3: show_breakeven_calculator()
        with t4:
            show_average_down_calculator()
    with group_invest:
        i1,i2,i3 = st.tabs(["Harga Wajar", "Dividen & Portofolio", "Pertumbuhan"])
        with i1: show_fair_value_calculator()
        with i2:
            d1,d2 = st.tabs(["Dividen", "Alokasi Portofolio"])
            with d1: show_dividend_calculator()
            with d2: show_portfolio_calculator()
        with i3:
            g1,g2 = st.tabs(["CAGR", "Compound"])
            with g1: show_cagr_calculator()
            with g2: show_compound_calculator()
    with group_action:
        a1,a2 = st.tabs(["Stock Split", "Right Issue"])
        with a1: show_stock_split_calculator()
        with a2: show_right_issue_calculator()


def show_program():
    st.title("🎯 Program Kami")

    st.markdown("""
    Kami menyediakan ekosistem yang mendukung pengembangan
    kemampuan dan aktivitas trading.

    ### Program yang tersedia

    - **Market Analysis** — memahami kondisi pasar.
    - **Trading Education** — pembelajaran strategi trading.
    - **Stock Screening** — mencari kandidat saham.
    - **AI Technology** — pemanfaatan teknologi AI untuk analisis.
    - **Trading Community** — berbagi wawasan dan pengalaman.
    """)

    login_button("login_program")


def show_mentor():
    st.title("👨‍🏫 Tim Mentor")

    st.caption(
        "Kenali mentor SALVA N FRIENDS yang siap berbagi "
        "pengalaman dan wawasan trading."
    )

    mentors = [
        ("Adi Tyas Jaya S", "KIM", "👨‍💼"),
        ("Anton Muhammad Dzaky", "MEDE", "👨‍💼"),
        ("Salva Nur Hamid", "SALVA", "👨‍💼"),
        ("Kresna Wahyu Jatmiko", "KRESNA", "👨‍💼"),
    ]

    cols = st.columns(2)

    for index, (name, nickname, icon) in enumerate(mentors):
        with cols[index % 2]:
            render_html(f"""
            <div class="feature-card" style="
                min-height:150px;
                text-align:center;
                padding:25px 15px;
            ">
                <div style="font-size:38px;margin-bottom:12px;">
                    {icon}
                </div>

                <h3 style="margin-bottom:8px;">
                    {name}
                </h3>

                <div style="
                    display:inline-block;
                    padding:6px 18px;
                    border-radius:20px;
                    border:1px solid rgba(64,220,255,.45);
                    background:rgba(20,75,110,.3);
                    color:#40dcff;
                    font-size:12px;
                    font-weight:800;
                    letter-spacing:1px;
                ">
                    {nickname}
                </div>
            </div>
            """)

    login_button("login_mentor")



def show_about():
    st.title("🌌 Tentang SALVA N FRIENDS")

    st.markdown("""
    **SALVA N FRIENDS** merupakan ekosistem yang berfokus
    pada analisis pasar saham, edukasi trading, teknologi,
    dan komunitas.

    ### Visi

    Membantu trader mengembangkan kebiasaan analisis
    yang lebih terarah dan disiplin.

    ### Misi

    - Menyediakan sarana analisis saham.
    - Mendukung pembelajaran trading.
    - Mengembangkan pemanfaatan teknologi.
    - Membangun komunitas yang saling mendukung.
    """)

    st.markdown("## Hubungi Kami")

    st.write(
        "Ada pertanyaan seputar program, membership, atau pembayaran? "
        "Hubungi admin kami, atau gabung grup Telegram & komunitas SALVA N FRIENDS."
    )

    # LOAD ICON WHATSAPP
    st.markdown("""
    <link rel="stylesheet"
    href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <a href="https://wa.me/6282246197912" target="_blank"
        style="display:block;text-align:center;padding:12px;
        background:#25D366;color:white;border-radius:10px;
        text-decoration:none;font-weight:bold;">
        <i class="fa-brands fa-whatsapp"></i>
        WhatsApp Admin 1 · 0822-4619-7912
        </a>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <a href="https://wa.me/6282143005732" target="_blank"
        style="display:block;text-align:center;padding:12px;
        background:#25D366;color:white;border-radius:10px;
        text-decoration:none;font-weight:bold;">
        <i class="fa-brands fa-whatsapp"></i>
        WhatsApp Admin 2 · 0821-4300-5732
        </a>
        """, unsafe_allow_html=True)

    login_button("login_about")


def show_footer():
    render_html("""
    <div class="footer-line"></div>
    """)

    st.caption(
        "© 2026 SALVA N FRIENDS | Swing Trading Scanner V.2"
    )

    st.caption(
        "Disclaimer: Informasi dan sinyal yang ditampilkan "
        "hanya untuk referensi analisis, bukan rekomendasi "
        "untuk membeli atau menjual saham. "
        "DYOR — Do Your Own Research."
    )



def get_app_pages():
    """Ambil daftar halaman dari folder pages/ bila tersedia."""
    pages_dir = ROOT_DIR / "pages"

    if not pages_dir.is_dir():
        return []

    ignored = {"__init__.py"}
    return sorted(
        [
            file for file in pages_dir.glob("*.py")
            if file.name not in ignored and not file.name.startswith("_")
        ],
        key=lambda file: file.name.lower()
    )


def render_role_page_links(role):
    """Tampilkan halaman aplikasi sesuai role akun."""
    pages = get_app_pages()

    restricted_pages = {
        "Running_Trade.py",
        "Foreign_Activity.py"
    }

    if role == "user":
        pages = [
            page for page in pages
            if page.name not in restricted_pages
        ]

    if not pages:
        st.info(
            "Belum ada halaman aplikasi yang ditemukan di folder "
            "'pages/'. Letakkan file halaman aplikasi di folder tersebut "
            "agar tautannya muncul di sini."
        )
        return

    st.markdown("### Menu Aplikasi")

    cols = st.columns(2)

    for index, page in enumerate(pages):
        label = page.stem.replace("_", " ")
        with cols[index % 2]:
            st.page_link(
                f"pages/{page.name}",
                label=label,
                use_container_width=True
            )


def show_role_dashboard(role):
    """Dashboard Admin dan User dipisahkan berdasarkan Level akun."""
    role = str(role or "").strip().lower()
    nama = st.session_state.get("nama", "Pengguna")
    email = st.session_state.get("email", "")
    expiry = st.session_state.get("expiry", "")
    remaining = st.session_state.get("remaining_days")

    with st.sidebar:
        st.markdown("## SALVA N FRIENDS")
        st.caption("TRADING ECOSYSTEM")
        st.divider()
        st.write(f"**Nama:** {nama}")
        if email:
            st.caption(email)
        st.write(
            "**Hak akses:** "
            + ("Administrator" if role == "admin" else "User")
        )

        if role == "user":
            if expiry:
                st.caption(f"Masa aktif sampai: {expiry}")
            if remaining is not None:
                st.caption(f"Sisa masa aktif: {remaining} hari")

        st.divider()
        if st.button(
            "Keluar / Logout",
            use_container_width=True,
            type="primary"
        ):
            auth.logout_user()

    show_market_ticker_tape()

    if role == "admin":
        st.title("🛡️ Dashboard Administrator")
        st.caption(
            "Pusat kontrol SALVA N FRIENDS. Menu administrator "
            "hanya ditampilkan untuk akun dengan Level = Admin."
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Status Login", "Aktif")
        col2.metric("Hak Akses", "ADMIN")
        col3.metric("Masa Aktif", "Tanpa Batas")

        st.success(
            f"Selamat datang, {nama}. Anda masuk sebagai Administrator."
        )
        st.markdown("### Akses Administrator")
        st.write(
            "Administrator dapat membuka seluruh halaman aplikasi, "
            "termasuk halaman khusus Admin."
        )

    elif role == "user":
        st.title("📊 Dashboard Member")
        st.caption(
            "Area pengguna SALVA N FRIENDS. Halaman khusus Admin "
            "tidak ditampilkan untuk akun User."
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Status Login", "Aktif")
        col2.metric("Hak Akses", "USER")
        col3.metric(
            "Sisa Masa Aktif",
            f"{remaining} hari" if remaining is not None else "-"
        )

        st.success(
            f"Selamat datang, {nama}. Anda masuk sebagai User."
        )
        st.markdown("### Akses Member")
        st.write(
            "Anda dapat membuka halaman aplikasi yang disediakan "
            "untuk akun User."
        )

    else:
        st.error("Level akun tidak dikenali. Silakan hubungi Admin.")
        if st.button("Logout"):
            auth.logout_user()
        return

    st.divider()
    show_scanner_previews()
    st.divider()
    render_role_page_links(role)
    show_footer()


def render_dashboard():

    load_design()
    show_galaxy_effects()
    show_planet_animation()

    # Session yang sudah login selalu diarahkan ke dashboard sesuai Level.
    if st.session_state.get("authenticated", False):
        if auth.check_login():
            show_role_dashboard(
                str(st.session_state.get("role", "")).strip().lower()
            )
            return

    # Tombol login dari halaman publik membuka form autentikasi.
    if st.session_state.get("show_login", False):
        show_brand_header()
        auth.show_login()

        if st.button("← Kembali ke Beranda", key="back_to_public_home"):
            st.session_state.show_login = False
            st.rerun()

        show_footer()
        return

    # Pengunjung yang belum login tetap melihat website publik.
    show_brand_header()
    public_navigation()

    st.write("")

    current_page = st.session_state.get(
        "public_page",
        "Home"
    )

    if current_page == "Home":
        show_home()

    elif current_page == "Dashboard":
        show_dashboard()

    elif current_page == "Kalkulator Saham":
        show_signal()

    elif current_page == "Market Movers":
        show_market_movers()

    elif current_page == "Program Kami":
        show_program()

    elif current_page == "Tim Mentor":
        show_mentor()

    elif current_page == "Tentang Kami":
        show_about()

    else:
        show_home()

    show_footer()
