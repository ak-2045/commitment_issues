import streamlit as st
THEME_COLORS = {
    'primary': '#10b981',
    'secondary': '#22c55e',
    'accent': '#00ff87',
    'background': '#020304',
    'card_bg': 'rgba(8, 13, 22, 0.65)',
    'border': 'rgba(16, 185, 129, 0.12)',
    'text': '#f8fafc',
    'text_muted': '#8fa3ad',
    'success': '#22c55e',
    'warning': '#f59e0b',
    'danger': '#ef4444'
}

def inject_custom_theme():
    css = """
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <script src="https://unpkg.com/lucide@latest"></script>

    <style>
    body::before {
        content: "";
        position: fixed;
        inset: 0;
        background-image:
            radial-gradient(1.4px 1.4px at 12% 18%, rgba(255,255,255,0.5), transparent),
            radial-gradient(1px 1px at 32% 62%, rgba(255,255,255,0.4), transparent),
            radial-gradient(2px 2px at 58% 28%, rgba(16, 185, 129, 0.5), transparent),
            radial-gradient(1px 1px at 74% 82%, rgba(255,255,255,0.4), transparent),
            radial-gradient(1.6px 1.6px at 90% 45%, rgba(0, 255, 135, 0.4), transparent),
            radial-gradient(1px 1px at 22% 90%, rgba(255,255,255,0.35), transparent),
            radial-gradient(1px 1px at 45% 40%, rgba(255,255,255,0.3), transparent),
            radial-gradient(1px 1px at 65% 70%, rgba(16,185,129,0.3), transparent);
        background-size: 550px 550px;
        pointer-events: none;
        z-index: 0;
        animation: twinkleStars 16s ease-in-out infinite alternate;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background-color: #010203;
        background-image:
            radial-gradient(ellipse 80% 50% at 50% -10%, rgba(16, 185, 129, 0.14) 0%, transparent 60%),
            radial-gradient(ellipse 60% 40% at 90% 100%, rgba(0, 255, 135, 0.04) 0%, transparent 55%),
            linear-gradient(rgba(16, 185, 129, 0.02) 1px, transparent 1px),
            linear-gradient(90deg, rgba(16, 185, 129, 0.02) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 42px 42px, 42px 42px;
        background-attachment: fixed;
        color: #f8fafc;
        font-family: 'Space Grotesk', sans-serif;
        overflow-x: hidden;
    }

    @keyframes twinkleStars {
        0% { opacity: 0.25; }
        50% { opacity: 0.6; }
        100% { opacity: 0.25; }
    }

    @keyframes quantumTitle {
        0% { text-shadow: 0 0 12px rgba(16, 185, 129, 0.35), 0 0 2px rgba(0,255,135,0.3); }
        50% { text-shadow: 0 0 26px rgba(16, 185, 129, 0.75), 0 0 46px rgba(0, 255, 135, 0.28); }
        100% { text-shadow: 0 0 12px rgba(16, 185, 129, 0.35), 0 0 2px rgba(0,255,135,0.3); }
    }

    @keyframes shimmerText {
        0% { background-position: 0% 50%; }
        100% { background-position: 200% 50%; }
    }

    @keyframes orbitSpin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    @keyframes ringPulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.35); }
        50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
    }

    .glow-title {
        animation: quantumTitle 4.5s infinite ease-in-out;
        letter-spacing: -0.01em;
    }

    header[data-testid="stHeader"] {
        background-color: rgba(2, 4, 6, 0.55);
        backdrop-filter: blur(14px);
        border-bottom: 1px solid rgba(16, 185, 129, 0.06);
    }

    section[data-testid="stSidebar"] {
        display: none !important;
    }
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
    }

    .glass-card {
        background: rgba(8, 13, 22, 0.6);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(16, 185, 129, 0.14);
        border-radius: 18px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 34px 0 rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255,255,255,0.02);
        transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.35s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.35s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        z-index: 1;
    }
    .glass-card:hover {
        border-color: rgba(16, 185, 129, 0.4);
        transform: translateY(-3px);
        box-shadow: 0 14px 44px rgba(16, 185, 129, 0.12);
    }

    .metric-card {
        background: rgba(8, 13, 22, 0.4);
        border: 1px solid rgba(16, 185, 129, 0.1);
        border-radius: 14px;
        padding: 16px;
        text-align: left;
        display: flex;
        align-items: center;
        gap: 16px;
        transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .metric-card:hover {
        border-color: rgba(16, 185, 129, 0.4);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(16, 185, 129, 0.1);
    }

    .metric-icon-box {
        background: rgba(16, 185, 129, 0.16);
        border-radius: 10px;
        padding: 10px;
        color: #10b981;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 0 16px rgba(16, 185, 129, 0.18);
    }

    .metric-val {
        font-size: 24px;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1.1;
    }

    .metric-lbl {
        font-size: 12.5px;
        color: #8fa3ad;
        font-weight: 400;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 600 !important;
        color: #f8fafc !important;
    }

    .gradient-text {
        background: linear-gradient(120deg, #10b981 0%, #22c55e 35%, #00ff87 60%, #10b981 100%);
        background-size: 220% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        animation: shimmerText 6s linear infinite;
    }

    div.stButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: #ffffff !important;
        border: none !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 16px 0 rgba(16, 185, 129, 0.4) !important;
        transition: all 0.25s ease-in-out !important;
    }

    div.stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 8px 24px 0 rgba(16, 185, 129, 0.6) !important;
    }

    div.stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }

    div.stTabs [data-baseweb="tab"] {
        background-color: rgba(8, 13, 22, 0.3);
        border: 1px solid rgba(16, 185, 129, 0.07);
        border-radius: 10px;
        padding: 8px 16px;
        color: #8fa3ad;
    }

    div.stTabs [aria-selected="true"] {
        background: rgba(16, 185, 129, 0.16) !important;
        border-color: #10b981 !important;
        color: #f8fafc !important;
    }

    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #010203;
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(16, 185, 129, 0.45);
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
    st.html('<script>parent.lucide.createIcons();</script>')

def render_glass_container_start():
    return st.markdown('<div class="glass-card">', unsafe_allow_html=True)

def render_glass_container_end():
    return st.markdown('</div>', unsafe_allow_html=True)