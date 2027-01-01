from __future__ import annotations

import html
import os
from typing import Any
from urllib.parse import quote

import requests
import streamlit as st


# ================================================================
# PAGE CONFIGURATION
# ================================================================
st.set_page_config(
    page_title="MedRAG | Clinical AI Workspace",
    page_icon="🦺",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE = os.getenv(
    "MEDRAG_API_URL",
    "http://127.0.0.1:8001",
).rstrip("/")

TIMEOUT = 45


# ================================================================
# VISUAL SYSTEM
# ================================================================
st.markdown(
    """
    <style>
    @import url(
      'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap'
    );

    :root {
        --navy: #10213d;
        --blue: #2878d0;
        --cyan: #20b9c6;
        --ink: #1b2b45;
        --muted: #78889d;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #f5f8fc 0%, #edf4fa 100%);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1660px;
        padding-top: 1.15rem;
        padding-bottom: 2rem;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101d35 0%, #152b4b 100%);
        border-right: 1px solid #203754;
    }

    [data-testid="stSidebar"] > div {
        padding: 1.2rem .85rem 1rem;
    }

    [data-testid="stSidebar"] * {
        color: #eaf1fb;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #aebfd4;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 7px 8px 24px;
    }

    .brand-mark {
        width: 46px;
        height: 46px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 15px;
        background: linear-gradient(140deg, #25c5ce, #3188e5);
        font-size: 25px;
        color: white;
        box-shadow: 0 8px 20px #09172c;
    }

    .brand-name {
        font: 800 25px 'Plus Jakarta Sans', sans-serif;
        letter-spacing: -.8px;
        color: #fff;
        line-height: 1.1;
    }

    .brand-tag {
        font-size: 9px;
        letter-spacing: 1.6px;
        color: #91a9c7;
        text-transform: uppercase;
        margin-top: 5px;
    }

    .side-kicker {
        color: #7890af;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        margin: 16px 8px 7px;
    }

    [data-testid="stSidebar"] div[data-testid="stRadio"] > label {
        display: none;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 5px;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] label {
        padding: 9px 12px;
        border-radius: 10px;
        border: 1px solid transparent;
        color: #c4d1e2 !important;
        font-weight: 600;
        font-size: 13px;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(255,255,255,.07);
    }

    [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(
            90deg,
            rgba(43,139,216,.28),
            rgba(43,139,216,.08)
        );
        border-color: rgba(87,174,232,.22);
        color: #fff !important;
    }

    .side-info {
        background: rgba(255,255,255,.065);
        border: 1px solid rgba(255,255,255,.09);
        border-radius: 14px;
        padding: 14px;
        margin: 24px 3px 8px;
        color: #c5d4e6;
        font-size: 11px;
        line-height: 1.9;
    }

    .side-info strong {
        color: white;
        font-size: 11px;
        letter-spacing: .5px;
    }

    .side-bottom {
        text-align: center;
        color: #8197b4;
        font-size: 10px;
        line-height: 1.6;
        padding: 17px 0 4px;
    }

    /* TOP BAR + HERO */

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        margin: 2px 2px 16px;
        padding: 2px 3px;
    }

    .topbar-eyebrow {
        color: #8292a8;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.65px;
        text-transform: uppercase;
    }

    .topbar-title {
        color: #203653;
        font: 800 15px 'Plus Jakarta Sans', sans-serif;
        margin-top: 3px;
    }

    .topbar-right {
        display: flex;
        align-items: center;
        gap: 12px;
        /* Keep the app status/version clear of Streamlit's native toolbar. */
        margin-right: 88px;
        flex-shrink: 0;
    }

    .topbar-status {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 7px 11px;
        border: 1px solid #d9eee8;
        border-radius: 30px;
        background: #f0faf6;
        color: #16836f;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: .45px;
        white-space: nowrap;
    }

    .topbar-status.offline {
        color: #bd514b;
        border-color: #f2d9d7;
        background: #fff5f4;
    }

    .status-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #20b58d;
        box-shadow: 0 0 0 3px rgba(32,181,141,.12);
    }

    .topbar-status.offline .status-dot {
        background: #d85d56;
        box-shadow: 0 0 0 3px rgba(216,93,86,.12);
    }

    .topbar-version {
        color: #8998aa;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .hero {
        position: relative;
        overflow: hidden;
        border-radius: 22px;
        padding: 29px 34px;
        min-height: 190px;
        margin-bottom: 19px;
        background:
            radial-gradient(circle at 82% 18%, rgba(78,213,224,.25), transparent 24%),
            linear-gradient(112deg, #102544 0%, #164b78 55%, #087f91 100%);
        box-shadow: 0 14px 34px rgba(26,78,122,.14);
        isolation: isolate;
    }

    .hero:before {
        content: "";
        position: absolute;
        z-index: -1;
        right: 13%;
        top: -155px;
        width: 360px;
        height: 360px;
        border: 1px solid rgba(255,255,255,.13);
        border-radius: 50%;
        box-shadow:
            0 0 0 25px rgba(255,255,255,.035),
            0 0 0 52px rgba(255,255,255,.025);
    }

    .hero:after {
        content: "";
        position: absolute;
        z-index: -1;
        right: 4%;
        bottom: -95px;
        width: 250px;
        height: 250px;
        border-radius: 50%;
        background: rgba(35,199,204,.12);
        filter: blur(2px);
    }

    .hero-content {
        position: relative;
        z-index: 2;
        max-width: 66%;
    }

    .hero-kicker {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        color: #a8f0ed;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }

    .hero-kicker-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #55e2d4;
        box-shadow: 0 0 12px #55e2d4;
    }

    .hero h1 {
        color: #fff;
        font: 800 31px 'Plus Jakarta Sans', sans-serif;
        letter-spacing: -.8px;
        margin: 0 0 8px;
        line-height: 1.2;
    }

    .hero p {
        color: #d7eaf5;
        font-size: 12px;
        max-width: 650px;
        margin: 0;
        line-height: 1.7;
    }

    .hero-art {
        position: absolute;
        right: 2.2%;
        bottom: -3px;
        width: 33%;
        max-width: 370px;
        height: 185px;
        display: flex;
        align-items: end;
        justify-content: center;
        opacity: .96;
        pointer-events: none;
    }

    .hero-art svg {
        width: 100%;
        height: 100%;
        overflow: visible;
    }

    .hero-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        margin-top: 17px;
        padding: 7px 11px;
        border: 1px solid rgba(190,239,245,.25);
        border-radius: 9px;
        background: rgba(8,34,62,.24);
        color: #e0f8fa;
        font-size: 10px;
        font-weight: 700;
    }

    .hero-chip span {
        color: #67e4d9;
        font-size: 12px;
    }

    /* METRICS */

    .metric-card {
        background: #fff;
        border: 1px solid #e5edf5;
        border-radius: 16px;
        padding: 15px 16px;
        min-height: 102px;
        box-shadow: 0 5px 18px rgba(31,61,92,.035);
    }

    .metric-label {
        color: #71839a;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: .6px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .metric-icon {
        width: 31px;
        height: 31px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 10px;
        background: #eff7ff;
        font-size: 16px;
    }

    .metric-value {
        color: #172d4b;
        font: 800 25px 'Plus Jakarta Sans', sans-serif;
        margin-top: 5px;
        line-height: 1.15;
    }

    .metric-note {
        color: #93a0b1;
        font-size: 10px;
        margin-top: 5px;
    }

    /* SECTIONS */

    .section-title {
        font: 800 16px 'Plus Jakarta Sans', sans-serif;
        color: #1b2c46;
        margin: 2px 0 3px;
    }

    .section-note {
        color: #8997a9;
        font-size: 11px;
        margin-bottom: 13px;
    }

    .status-pill {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 20px;
        background: #e8f8f4;
        color: #148a78;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: .5px;
    }

    .status-offline {
        background: #fff0ef;
        color: #c34b43;
    }

    /* CHAT */

    /* CHAT TABLE OVERFLOW FIX */
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        min-width: 0 !important;
    }

    [data-testid="stChatMessage"] {
        min-width: 0 !important;
        max-width: 100% !important;
        overflow: hidden;
        box-sizing: border-box;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        min-width: 0 !important;
        max-width: 100% !important;
        width: 100% !important;
        overflow-x: auto !important;
        box-sizing: border-box;
    }

    [data-testid="stChatMessage"] table {
        display: block;
        max-width: 100% !important;
        width: 100% !important;
        overflow-x: auto !important;
        table-layout: auto;
        border-collapse: collapse;
    }

    [data-testid="stChatMessage"] th,
    [data-testid="stChatMessage"] td {
        overflow-wrap: anywhere;
        word-break: break-word;
    }


    .chat-intro {
        background: linear-gradient(135deg, #f2f8fd, #f7fbff);
        border: 1px solid #e5eef7;
        border-radius: 13px;
        padding: 15px;
        text-align: center;
        margin: 6px 0 13px;
    }

    .chat-robot {
        font-size: 34px;
        line-height: 1.3;
    }

    .chat-intro strong {
        color: #1c3556;
        font-size: 13px;
    }

    .chat-intro p {
        color: #8494a8;
        font-size: 10px;
        margin: 4px 0 0;
    }

    /* SOURCES */

    .source-line {
        padding: 10px 0;
        border-bottom: 1px solid #edf1f6;
    }

    .source-line:last-child {
        border-bottom: 0;
    }

    .source-title {
        color: #263954;
        font-size: 11px;
        font-weight: 700;
        overflow-wrap: anywhere;
        line-height: 1.4;
    }

    .source-meta {
        color: #91a0b1;
        font-size: 10px;
        margin-top: 3px;
    }

    .trust-footer {
        text-align: center;
        color: #91a0b1;
        font-size: 10px;
        letter-spacing: .5px;
        padding: 18px 0 0;
    }

    /* BUTTONS AND INPUTS */

    div.stButton > button {
        border-radius: 9px;
        border: 1px solid #dce7f2;
        background: #f7faff;
        color: #2d608f;
        font-weight: 700;
        font-size: 11px;
        min-height: 35px;
    }

    div.stButton > button:hover {
        border-color: #80b8e6;
        background: #eff7ff;
        color: #155d9c;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(100deg, #2879d2, #20aabb);
        color: white;
        border: 0;
    }

    div.stButton > button[kind="primary"]:hover {
        filter: brightness(1.05);
        color: white;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        border: 1px solid #dce6f0;
        border-radius: 9px;
        background: #fbfdff;
        font-size: 12px;
    }

    [data-testid="stFileUploader"] section {
        border: 1.5px dashed #b9cde0;
        border-radius: 12px;
        background: #f8fbfe;
    }

    [data-testid="stTabs"] button {
        font-size: 11px;
        font-weight: 700;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #fff;
        border: 1px solid #e5edf5;
        border-radius: 16px;
        box-shadow: 0 5px 18px rgba(31,61,92,.035);
    }

    .stAlert {
        border-radius: 10px;
    }

    @media (max-width: 1050px) {
        .hero h1 {
            font-size: 25px;
        }

        .hero-art {
            right: 0;
            width: 34%;
            opacity: .72;
        }
    }

    @media (max-width: 650px) {
        .topbar {
            align-items: flex-start;
        }

        .topbar-right {
            flex-direction: column;
            align-items: flex-end;
            gap: 5px;
            margin-right: 0;
        }

        .hero {
            padding: 23px 20px;
            min-height: 170px;
        }

        .hero-content {
            max-width: 100%;
        }

        .hero h1 {
            font-size: 23px;
        }

        .hero-art {
            display: none;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ================================================================
# API HELPERS
# ================================================================
def request_json(method: str, path: str, **kwargs: Any) -> Any:
    """Send an API request and return JSON or a readable error."""

    try:
        response = requests.request(
            method,
            f"{API_BASE}{path}",
            timeout=TIMEOUT,
            **kwargs,
        )

        response.raise_for_status()

        if not response.content:
            return {"success": True}

        return response.json()

    except requests.RequestException as exc:
        extra = ""

        if getattr(exc, "response", None) is not None:
            extra = f" — {exc.response.text[:400]}"

        return {"_error": f"{exc}{extra}"}

    except ValueError as exc:
        return {"_error": f"Invalid API response: {exc}"}


def get_list(data: Any, *keys: str) -> list:
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in keys:
            if isinstance(data.get(key), list):
                return data[key]

    return []


def field(
    item: Any,
    *keys: str,
    default: Any = "",
) -> Any:
    if isinstance(item, dict):
        for key in keys:
            if item.get(key) not in (None, ""):
                return item[key]

    return default


def show_error(data: Any) -> bool:
    if isinstance(data, dict) and data.get("_error"):
        st.error(data["_error"])
        return True

    return False


def is_api_online(data: Any) -> bool:
    """Check actual API health instead of assuming success."""

    if not isinstance(data, dict):
        return False

    if data.get("_error"):
        return False

    status = str(
        field(data, "status", "state", default="healthy")
    ).lower()

    return status in {"healthy", "ok", "online", "running"}


# ================================================================
# UI HELPERS
# ================================================================
def hero(title: str, subtitle: str) -> None:
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    status_class = "topbar-status" if online else "topbar-status offline"
    status_label = "API SYSTEM ONLINE" if online else "API SYSTEM OFFLINE"

    st.markdown(
        f"""
        <div class="topbar">
            <div>
                <div class="topbar-eyebrow">MEDRAG / WORKSPACE</div>
                <div class="topbar-title">Clinical Intelligence Platform</div>
            </div>
            <div class="topbar-right">
                <span class="{status_class}">
                    <span class="status-dot"></span>{status_label}
                </span>
                <span class="topbar-version">v1.2.0</span>
            </div>
        </div>
        <div class="hero">
            <div class="hero-content">
                <div class="hero-kicker">
                    <span class="hero-kicker-dot"></span>
                    CLINICAL KNOWLEDGE, MADE ACCESSIBLE
                </div>
                <h1>{safe_title}</h1>
                <p>{safe_subtitle}</p>
                <div class="hero-chip">
                    <span>✦</span> Evidence-led clinical research workspace
                </div>
            </div>
            <div class="hero-art" aria-hidden="true">
                <svg viewBox="0 0 360 205" role="img">
                    <defs>
                        <linearGradient id="coat" x1="0" y1="0" x2="1" y2="1">
                            <stop offset="0" stop-color="#f8fdff"/>
                            <stop offset="1" stop-color="#b9d8ed"/>
                        </linearGradient>
                        <linearGradient id="scrub" x1="0" y1="0" x2="1" y2="1">
                            <stop offset="0" stop-color="#54d8d1"/>
                            <stop offset="1" stop-color="#168ca9"/>
                        </linearGradient>
                    </defs>
                    <circle cx="265" cy="94" r="82" fill="#d9ffff" opacity=".08"/>
                    <circle cx="265" cy="94" r="62" fill="none" stroke="#d9ffff" stroke-opacity=".22"/>
                    <g transform="translate(112 17)">
                        <path d="M31 65 Q55 49 79 65 L94 145 L16 145 Z" fill="url(#coat)"/>
                        <path d="M43 67 L56 88 L68 67 L82 145 L29 145 Z" fill="url(#scrub)"/>
                        <path d="M42 62 L56 82 L70 62 L65 51 L47 51 Z" fill="#e9b99e"/>
                        <ellipse cx="56" cy="36" rx="25" ry="29" fill="#d99f83"/>
                        <path d="M31 36 Q26 7 55 7 Q82 7 81 36 L74 26 Q61 18 43 26 L34 42 Z" fill="#273d59"/>
                        <path d="M34 34 Q26 51 39 58 L43 48 Z" fill="#273d59"/>
                        <circle cx="47" cy="37" r="2" fill="#26364a"/>
                        <circle cx="65" cy="37" r="2" fill="#26364a"/>
                        <path d="M49 49 Q56 54 64 48" fill="none" stroke="#965e52" stroke-width="2" stroke-linecap="round"/>
                        <path d="M27 75 L5 105 L20 119 L38 92" fill="#d99f83"/>
                        <path d="M84 76 L104 101 L92 115 L74 92" fill="#d99f83"/>
                        <path d="M50 88 L62 88 L56 101 Z" fill="#fff"/>
                        <path d="M56 93 V119 M47 106 H65" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
                    </g>
                    <g transform="translate(236 80)">
                        <rect x="0" y="24" width="83" height="76" rx="22" fill="#f4fbff" stroke="#a9dce8" stroke-width="2"/>
                        <rect x="11" y="38" width="61" height="39" rx="13" fill="#183d61"/>
                        <circle cx="30" cy="57" r="5" fill="#55e4dc"/>
                        <circle cx="54" cy="57" r="5" fill="#55e4dc"/>
                        <path d="M33 68 Q42 75 51 68" fill="none" stroke="#b5f7f1" stroke-width="2.5" stroke-linecap="round"/>
                        <path d="M41 24 V13" stroke="#c9f8f5" stroke-width="4" stroke-linecap="round"/>
                        <circle cx="41" cy="8" r="6" fill="#56e1d7"/>
                        <rect x="20" y="100" width="43" height="9" rx="4.5" fill="#9fd9e6"/>
                        <path d="M-6 48 H0 M83 48 H89" stroke="#b8f3ef" stroke-width="5" stroke-linecap="round"/>
                    </g>
                    <g fill="#bff7f2">
                        <path d="M91 40 l4 10 10 4 -10 4 -4 10 -4 -10 -10 -4 10 -4z" opacity=".8"/>
                        <path d="M326 26 l3 7 7 3 -7 3 -3 7 -3 -7 -7 -3 7 -3z" opacity=".7"/>
                        <circle cx="220" cy="34" r="3" opacity=".8"/>
                        <circle cx="336" cy="142" r="4" opacity=".6"/>
                    </g>
                </svg>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def heading(title: str, note: str) -> None:
    st.markdown(
        f"""
        <div class="section-title">{html.escape(title)}</div>
        <div class="section-note">{html.escape(note)}</div>
        """,
        unsafe_allow_html=True,
    )


def metric(
    icon: str,
    label: str,
    value: str,
    note: str,
) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">
                {html.escape(label)}
                <span class="metric-icon">{icon}</span>
            </div>
            <div class="metric-value">
                {html.escape(value)}
            </div>
            <div class="metric-note">
                {html.escape(note)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def source_item(item: Any, kind: str) -> None:
    name = str(
        field(
            item,
            "filename",
            "file_name",
            "title",
            "name",
            default=(
                item
                if isinstance(item, str)
                else f"{kind} source"
            ),
        )
    )

    if kind == "PDF":
        pages = field(
            item,
            "page_count",
            "pages",
            "total_pages",
            default="",
        )

        meta = (
            f"Clinical guideline · {pages} pages"
            if pages
            else "Clinical guideline · PDF"
        )

        icon = "📄"

    else:
        pmid = field(item, "pmid", "PMID", default="")

        meta = (
            f"Research paper · PMID {pmid}"
            if pmid
            else "PubMed research paper"
        )

        icon = "📚"

    st.markdown(
        f"""
        <div class="source-line">
            <div class="source-title">
                {icon} &nbsp;{html.escape(name)}
            </div>
            <div class="source-meta">
                {html.escape(str(meta))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ================================================================
# CHAT HELPERS
# ================================================================
def ask_medrag(question: str) -> None:
    question = question.strip()

    if not question:
        st.warning("Please enter a question first.")
        return

    with st.spinner(
        "Searching your clinical knowledge base..."
    ):
        result = request_json(
            "POST",
            "/ask",
            json={"question": question},
        )

    if show_error(result):
        return

    answer = field(
        result,
        "answer",
        "response",
        "result",
        default=str(result),
    )

    sources = field(
        result,
        "sources",
        "source_nodes",
        default=[],
    )

    st.session_state.chat_history.append(
        {
            "question": question,
            "answer": str(answer),
            "sources": (
                sources
                if isinstance(sources, list)
                else []
            ),
        }
    )

    st.session_state.ask_input = ""


def chat_history() -> None:
    if not st.session_state.chat_history:
        st.markdown(
            """
            <div class="chat-intro">
                <div class="chat-robot">🤖</div>
                <strong>
                    Hello! I'm your MedRAG assistant.
                </strong>
                <p>
                    Ask a clinical question and I'll retrieve
                    evidence from your indexed sources.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for entry in st.session_state.chat_history[-4:]:
        with st.chat_message("user"):
            st.write(entry["question"])

        with st.chat_message(
            "assistant",
            avatar="🦺",
        ):
            st.write(entry["answer"])

            if entry.get("sources"):
                with st.expander(
                    "View supporting sources"
                ):
                    for src in entry["sources"]:
                        st.write(src)


# ================================================================
# SESSION STATE
# ================================================================
if "page" not in st.session_state:
    st.session_state.page = "Home"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "ask_input" not in st.session_state:
    st.session_state.ask_input = ""


# ================================================================
# FRESH API DATA
# ================================================================
docs_result = request_json("GET", "/documents")
papers_result = request_json("GET", "/pubmed")
health_result = request_json("GET", "/health")

docs = get_list(
    docs_result,
    "documents",
    "items",
    "files",
)

papers = get_list(
    papers_result,
    "papers",
    "articles",
    "items",
    "results",
)

online = is_api_online(health_result)


# ================================================================
# SIDEBAR
# ================================================================
with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <div class="brand-mark">✓</div>
            <div>
                <div class="brand-name">MedRAG</div>
                <div class="brand-tag">
                    Clinical AI Assistant
                </div>
            </div>
        </div>

        <div class="side-kicker">
            Workspace
        </div>
        """,
        unsafe_allow_html=True,
    )

    pages = [
        "Home",
        "Documents",
        "PubMed Papers",
        "Ask MedRAG",
        "About",
    ]

    current_page = st.session_state.page

    if current_page not in pages:
        current_page = "Home"

    chosen = st.radio(
        "Workspace navigation",
        pages,
        index=pages.index(current_page),
        label_visibility="collapsed",
        key="main_nav",
    )

    st.session_state.page = chosen

    st.markdown(
        """
        <div class="side-info">
            <strong>PROJECT INFO</strong><br>
            <span style="color:#91a8c4">Powered by</span><br>
            ◆ LlamaIndex &nbsp; ◆ Qdrant<br>
            ◆ Groq LLM &nbsp; ◆ FastAPI<br>
            <span style="color:#91a8c4">
                Version 1.2.0
            </span>
        </div>

        <div class="side-bottom">
            Better Research.<br>
            Better Healthcare.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ================================================================
# HOME
# ================================================================
if st.session_state.page == "Home":

    hero(
        "Welcome to MedRAG!",
        "Your intelligent clinical research assistant — explore trusted guidelines and medical literature with evidence-backed answers.",
    )

    metric_cols = st.columns(4, gap="medium")

    with metric_cols[0]:
        metric(
            "📄",
            "PDF DOCUMENTS",
            str(len(docs)),
            "Indexed clinical guidelines",
        )

    with metric_cols[1]:
        metric(
            "📚",
            "PUBMED PAPERS",
            str(len(papers)),
            "Research records indexed",
        )

    with metric_cols[2]:
        metric(
            "✓",
            "TESTS PASSED",
            "66",
            "Latest verified test suite",
        )

    with metric_cols[3]:
        metric(
            "✦",
            "SYSTEM STATUS",
            "Online" if online else "Offline",
            "FastAPI connection",
        )

    st.markdown(
        "<div style='height:13px'></div>",
        unsafe_allow_html=True,
    )

    left, middle, right = st.columns(
        [1.02, 1.24, .92],
        gap="medium",
    )

    # ------------------------------------------------------------
    # LEFT COLUMN
    # ------------------------------------------------------------
    with left:

        with st.container(border=True):

            heading(
                "Upload Clinical Guidelines",
                "Add PDF guidelines to your knowledge base",
            )

            uploaded = st.file_uploader(
                "Choose a PDF guideline",
                type=["pdf"],
                key="home_upload",
            )

            if uploaded and st.button(
                "⬆  Upload and index PDF",
                type="primary",
                use_container_width=True,
                key="home_upload_action",
            ):

                with st.spinner(
                    "Uploading and indexing..."
                ):
                    result = request_json(
                        "POST",
                        "/documents/upload",
                        files={
                            "file": (
                                uploaded.name,
                                uploaded.getvalue(),
                                "application/pdf",
                            )
                        },
                    )

                if not show_error(result):
                    st.success(
                        "PDF uploaded and indexed."
                    )
                    st.rerun()

        with st.container(border=True):

            heading(
                "Search PubMed Research",
                "Discover and index relevant medical papers",
            )

            with st.form("home_pubmed_form"):

                pubmed_query = st.text_input(
                    "Search query",
                    placeholder=(
                        "e.g. hypertension AND blood pressure"
                    ),
                )

                max_results = st.selectbox(
                    "Number of papers",
                    [5, 10, 20],
                    index=0,
                )

                search_pubmed = st.form_submit_button(
                    "⌕  Search PubMed",
                    type="primary",
                    use_container_width=True,
                )

            if search_pubmed:

                if not pubmed_query.strip():
                    st.warning(
                        "Enter a search query."
                    )

                else:
                    with st.spinner(
                        "Searching PubMed and indexing..."
                    ):
                        result = request_json(
                            "POST",
                            "/pubmed/search",
                            json={
                                "query": pubmed_query.strip(),
                                "max_results": max_results,
                            },
                        )

                    if not show_error(result):
                        st.success(
                            "PubMed search completed."
                        )
                        st.rerun()

    # ------------------------------------------------------------
    # MIDDLE COLUMN
    # ------------------------------------------------------------
    with middle:

        with st.container(border=True):

            top_a, top_b = st.columns([3, 1])

            with top_a:
                heading(
                    "Ask MedRAG",
                    "Ask questions from your clinical knowledge base",
                )

            with top_b:

                status_class = (
                    "status-pill"
                    if online
                    else "status-pill status-offline"
                )

                status_text = (
                    "● ONLINE"
                    if online
                    else "● OFFLINE"
                )

                st.markdown(
                    f"""
                    <div style="text-align:right;padding-top:5px">
                        <span class="{status_class}">
                            {status_text}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            chat_history()

            st.markdown("**Suggested questions**")

            suggestions = [
                "What is the recommended target blood pressure for adults?",
                "Summarize the key hypertension treatment recommendations.",
                "What evidence supports lifestyle changes for hypertension?",
            ]

            for idx, suggestion in enumerate(suggestions):

                if st.button(
                    suggestion,
                    key=f"home_suggestion_{idx}",
                    use_container_width=True,
                ):
                    st.session_state.ask_input = suggestion
                    st.rerun()

            with st.form(
                "home_ask_form",
                clear_on_submit=True,
            ):

                question = st.text_input(
                    "Ask a question",
                    value=st.session_state.ask_input,
                    placeholder="Type your clinical question...",
                    label_visibility="collapsed",
                )

                send = st.form_submit_button(
                    "➤  Ask MedRAG",
                    type="primary",
                    use_container_width=True,
                )

            if send:
                ask_medrag(question)
                st.rerun()

            if (
                st.session_state.chat_history
                and st.button(
                    "Clear conversation",
                    key="home_clear_chat",
                )
            ):
                st.session_state.chat_history = []
                st.session_state.ask_input = ""
                st.rerun()

    # ------------------------------------------------------------
    # RIGHT COLUMN
    # ------------------------------------------------------------
    with right:

        with st.container(border=True):

            heading(
                "Knowledge Sources",
                "Your indexed clinical references",
            )

            pdf_tab, pubmed_tab = st.tabs(
                ["📄 PDFs", "📚 PubMed"]
            )

            with pdf_tab:

                if docs:
                    for item in docs[:5]:
                        source_item(item, "PDF")

                    if len(docs) > 5:
                        st.caption(
                            f"+ {len(docs) - 5} more documents"
                        )

                else:
                    st.caption(
                        "No PDF documents indexed yet."
                    )

            with pubmed_tab:

                if papers:
                    for item in papers[:5]:
                        source_item(item, "PubMed")

                    if len(papers) > 5:
                        st.caption(
                            f"+ {len(papers) - 5} more papers"
                        )

                else:
                    st.caption(
                        "No PubMed papers indexed yet."
                    )

        with st.container(border=True):

            heading(
                "Quick Actions",
                "Jump to a workspace",
            )

            if st.button(
                "□  View Documents",
                key="go_docs",
                use_container_width=True,
            ):
                st.session_state.page = "Documents"
                st.rerun()

            if st.button(
                "⌕  View PubMed Papers",
                key="go_pubmed",
                use_container_width=True,
            ):
                st.session_state.page = "PubMed Papers"
                st.rerun()

            if st.button(
                "✧  Open Ask MedRAG",
                key="go_ask",
                use_container_width=True,
            ):
                st.session_state.page = "Ask MedRAG"
                st.rerun()

    st.markdown(
        """
        <div class="trust-footer">
            ✦ &nbsp; TRUSTED &nbsp; · &nbsp;
            ACCURATE &nbsp; · &nbsp;
            EVIDENCE-BASED &nbsp; ✦
        </div>
        """,
        unsafe_allow_html=True,
    )


# ================================================================
# DOCUMENTS
# ================================================================
elif st.session_state.page == "Documents":

    hero(
        "Clinical Documents",
        "Manage the PDF guidelines that power your MedRAG knowledge base.",
    )

    with st.container(border=True):

        heading(
            "Upload a clinical guideline",
            "PDF documents are processed and indexed by your MedRAG API.",
        )

        uploaded = st.file_uploader(
            "Choose a PDF",
            type=["pdf"],
            key="documents_upload",
        )

        if uploaded and st.button(
            "Upload and index",
            type="primary",
        ):

            with st.spinner("Uploading..."):

                result = request_json(
                    "POST",
                    "/documents/upload",
                    files={
                        "file": (
                            uploaded.name,
                            uploaded.getvalue(),
                            "application/pdf",
                        )
                    },
                )

            if not show_error(result):
                st.success("Document uploaded.")
                st.rerun()

    with st.container(border=True):

        heading(
            f"Indexed documents ({len(docs)})",
            "Review or remove documents from your knowledge base.",
        )

        if not docs:
            st.info("No documents indexed yet.")

        for idx, item in enumerate(docs):

            name = str(
                field(
                    item,
                    "filename",
                    "file_name",
                    "name",
                    "title",
                    default=(
                        item
                        if isinstance(item, str)
                        else "Clinical document"
                    ),
                )
            )

            c1, c2 = st.columns([5, 1])

            with c1:

                st.markdown(
                    f"📄 **{html.escape(name)}**"
                )

                if isinstance(item, dict):
                    st.caption(
                        "Pages: "
                        + str(
                            field(
                                item,
                                "page_count",
                                "pages",
                                "total_pages",
                                default="—",
                            )
                        )
                    )

            with c2:

                if st.button(
                    "Delete",
                    key=f"delete_{idx}",
                ):
                    st.session_state[
                        f"confirm_{idx}"
                    ] = True

            if st.session_state.get(
                f"confirm_{idx}"
            ):

                st.warning(
                    f"Delete {name}?"
                )

                yes, no = st.columns(2)

                with yes:

                    if st.button(
                        "Confirm delete",
                        key=f"yes_{idx}",
                    ):

                        result = request_json(
                            "DELETE",
                            f"/documents/{quote(name, safe='')}",
                        )

                        if not show_error(result):
                            st.session_state[
                                f"confirm_{idx}"
                            ] = False

                            st.rerun()

                with no:

                    if st.button(
                        "Cancel",
                        key=f"no_{idx}",
                    ):
                        st.session_state[
                            f"confirm_{idx}"
                        ] = False

                        st.rerun()

            st.divider()


# ================================================================
# PUBMED PAPERS
# ================================================================
elif st.session_state.page == "PubMed Papers":

    hero(
        "PubMed Research Library",
        "Search, index and review medical research papers from PubMed.",
    )

    with st.container(border=True):

        heading(
            "Search PubMed",
            "Use terms and Boolean operators such as AND, OR and NOT.",
        )

        with st.form("pubmed_search_page"):

            query = st.text_input(
                "Search terms",
                placeholder="e.g. hypertension AND blood pressure",
            )

            limit = st.selectbox(
                "Maximum papers",
                [5, 10, 20, 50],
            )

            submitted = st.form_submit_button(
                "Search and index papers",
                type="primary",
            )

        if submitted:

            if not query.strip():
                st.warning("Enter a search query.")

            else:

                with st.spinner(
                    "Searching PubMed..."
                ):

                    result = request_json(
                        "POST",
                        "/pubmed/search",
                        json={
                            "query": query.strip(),
                            "max_results": limit,
                        },
                    )

                if not show_error(result):
                    st.success(
                        "PubMed search completed."
                    )
                    st.rerun()

    with st.container(border=True):

        heading(
            f"Indexed research papers ({len(papers)})",
            "Research records currently available in your knowledge base.",
        )

        if not papers:
            st.info(
                "No PubMed papers indexed yet."
            )

        for item in papers:

            title = str(
                field(
                    item,
                    "title",
                    "name",
                    default="Untitled research paper",
                )
            )

            pmid = field(
                item,
                "pmid",
                "PMID",
                default="N/A",
            )

            abstract = field(
                item,
                "abstract",
                "summary",
                default="",
            )

            st.markdown(
                f"**{html.escape(title)}**"
            )

            st.caption(
                f"PMID: {html.escape(str(pmid))}"
            )

            if abstract:

                abstract_text = str(abstract)

                st.write(
                    abstract_text[:900]
                    + (
                        "…"
                        if len(abstract_text) > 900
                        else ""
                    )
                )

            st.divider()


# ================================================================
# ASK MEDRAG
# ================================================================
elif st.session_state.page == "Ask MedRAG":

    hero(
        "Ask MedRAG",
        "Explore your indexed clinical guidelines and medical research with evidence-grounded answers.",
    )

    with st.container(border=True):

        heading(
            "Clinical Research Assistant",
            "Responses are generated using the sources indexed in your local knowledge base.",
        )

        chat_history()

        with st.form(
            "ask_page_form",
            clear_on_submit=True,
        ):

            question = st.text_input(
                "Your question",
                value=st.session_state.ask_input,
                placeholder="Ask a clinical research question...",
            )

            submitted = st.form_submit_button(
                "➤  Ask MedRAG",
                type="primary",
            )

        if submitted:
            ask_medrag(question)
            st.rerun()

        if st.button(
            "Clear conversation",
            key="ask_page_clear",
        ):
            st.session_state.chat_history = []
            st.session_state.ask_input = ""
            st.rerun()


# ================================================================
# ABOUT
# ================================================================
elif st.session_state.page == "About":

    hero(
        "About MedRAG",
        "Clinical guideline retrieval-augmented generation, from ingestion to evidence-backed answers.",
    )

    with st.container(border=True):

        heading(
            "What is MedRAG?",
            "A research assistant for exploring trusted clinical information.",
        )

        st.write(
            "MedRAG combines clinical document retrieval "
            "with a language model to help explore medical evidence."
        )

        st.write(
            "Upload clinical guideline PDFs, search and index "
            "PubMed research, and ask questions against the "
            "indexed knowledge base."
        )

        st.info(
            "MedRAG is intended for research and educational "
            "support, not as a substitute for professional "
            "medical judgement."
        )

        st.markdown("**Technology stack**")

        st.write(
            "LlamaIndex · Qdrant · FastEmbed · Groq · "
            "FastAPI · Streamlit · PyMuPDF · PubMed"
        )
