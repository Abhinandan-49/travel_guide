import streamlit as st
import json, hashlib, os
from pathlib import Path

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="NomadOS · Smart Travel Platform",
    page_icon="🧭",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Shared CSS ───────────────────────────────────────────────
def load_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,400;0,600;1,400&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    .stApp {
        background: #0F0A00;
        color: #E8DFD0;
    }

    /* ── Auth card ── */
    .auth-wrap {
        min-height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 2rem 1rem;
    }
    .auth-card {
        background: rgba(26,18,9,0.85);
        border: 1px solid rgba(249,115,22,0.2);
        border-radius: 20px;
        padding: 2.5rem 2rem;
        width: 100%;
        max-width: 420px;
        margin: 0 auto;
        box-shadow: 0 0 40px rgba(249,115,22,0.06), 0 8px 32px rgba(0,0,0,0.4);
        backdrop-filter: blur(12px);
    }
    .brand {
        font-family: 'Playfair Display', serif;
        font-size: 2.2rem;
        color: #F97316;
        text-align: center;
        margin-bottom: 0.25rem;
        letter-spacing: -0.5px;
    }
    .brand-sub {
        text-align: center;
        font-size: 13px;
        color: #A89070;
        margin-bottom: 2rem;
    }

    /* ── Inputs ── */
    .stTextInput > div > div > input {
        background: #0F0A00 !important;
        border: 1px solid #3D2E1A !important;
        border-radius: 10px !important;
        color: #E8DFD0 !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 14px !important;
        padding: 10px 14px !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #F97316 !important;
        box-shadow: 0 0 0 3px rgba(249,115,22,0.15) !important;
    }
    .stTextInput > label {
        color: #A89070 !important;
        font-size: 12px !important;
        font-weight: 500 !important;
        letter-spacing: 0.05em !important;
        text-transform: uppercase !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #F97316, #EA580C) !important;
        color: #0F0A00 !important;
        border: none !important;
        border-radius: 10px !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        padding: 12px !important;
        cursor: pointer !important;
        transition: opacity 0.2s, transform 0.15s !important;
        letter-spacing: 0.02em !important;
    }
    .stButton > button:hover {
        opacity: 0.9 !important;
        transform: translateY(-1px) !important;
    }
    .stButton > button:active {
        transform: translateY(0px) !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: #1A1209;
        border-radius: 10px;
        gap: 0;
        border: 1px solid #3D2E1A;
        padding: 4px;
        margin-bottom: 1.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #A89070;
        border-radius: 8px;
        font-family: 'Outfit', sans-serif;
        font-size: 13px;
        font-weight: 500;
        padding: 8px 20px;
        border: none;
        transition: all 0.2s;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #F97316, #EA580C) !important;
        color: #0F0A00 !important;
    }

    /* ── Alerts ── */
    .stAlert {
        border-radius: 10px !important;
        font-size: 13px !important;
    }

    /* ── Divider ── */
    hr { border-color: #2A1F0F !important; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1A1209 0%, #0F0A00 100%) !important;
        border-right: 1px solid #3D2E1A !important;
    }
    section[data-testid="stSidebar"] * {
        color: #E8DFD0 !important;
    }

    /* ── Page container ── */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
        max-width: 1100px !important;
    }

    /* ── Cards ── */
    .card {
        background: rgba(26,18,9,0.7);
        border: 1px solid #3D2E1A;
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        transition: border-color 0.2s, box-shadow 0.2s;
        backdrop-filter: blur(8px);
    }
    .card:hover {
        border-color: rgba(249,115,22,0.35);
        box-shadow: 0 4px 20px rgba(249,115,22,0.08);
    }
    .card-title {
        font-size: 11px;
        color: #A89070;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .card-value {
        font-family: 'Playfair Display', serif;
        font-size: 2rem;
        color: #E8DFD0;
        line-height: 1.1;
    }
    .card-delta {
        font-size: 12px;
        color: #4ADE80;
        margin-top: 4px;
    }

    /* ── Section headings ── */
    .section-label {
        font-size: 11px;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #A89070;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    .page-title {
        font-family: 'Playfair Display', serif;
        font-size: 1.9rem;
        color: #E8DFD0;
        margin-bottom: 0.25rem;
        line-height: 1.2;
    }
    .page-sub {
        font-size: 14px;
        color: #A89070;
        margin-bottom: 2rem;
    }

    /* ── Nav pills ── */
    .nav-pill {
        display: inline-block;
        background: rgba(61,46,26,0.6);
        border: 1px solid #3D2E1A;
        border-radius: 99px;
        padding: 4px 14px;
        font-size: 12px;
        color: #A89070;
        margin: 2px;
    }

    /* ── Select boxes ── */
    .stSelectbox > div > div {
        background: #1A1209 !important;
        border: 1px solid #3D2E1A !important;
        border-radius: 10px !important;
        color: #E8DFD0 !important;
    }
    .stDateInput > div > div > input {
        background: #1A1209 !important;
        border: 1px solid #3D2E1A !important;
        border-radius: 10px !important;
        color: #E8DFD0 !important;
    }

    /* ── Metric ── */
    [data-testid="metric-container"] {
        background: rgba(26,18,9,0.8);
        border: 1px solid #3D2E1A;
        border-radius: 14px;
        padding: 1rem 1.25rem;
        backdrop-filter: blur(8px);
        transition: border-color 0.2s;
    }
    [data-testid="metric-container"]:hover {
        border-color: rgba(249,115,22,0.3);
    }
    [data-testid="metric-container"] label {
        color: #A89070 !important;
        font-size: 11px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.07em !important;
        font-weight: 600 !important;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-family: 'Playfair Display', serif !important;
        font-size: 1.8rem !important;
        color: #E8DFD0 !important;
    }

    /* ── Spinner ── */
    .stSpinner > div { border-top-color: #F97316 !important; }

    /* ── Checkbox ── */
    .stCheckbox label { color: #A89070 !important; font-size: 13px !important; }

    /* ── Number input ── */
    .stNumberInput input {
        background: #1A1209 !important;
        border: 1px solid #3D2E1A !important;
        color: #E8DFD0 !important;
        border-radius: 10px !important;
    }

    /* ── Expander ── */
    .stExpander {
        border: 1px solid #3D2E1A !important;
        border-radius: 12px !important;
        background: rgba(26,18,9,0.6) !important;
    }

    /* ── DataFrame / tables ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* ── Progress bar ── */
    .stProgress > div > div {
        background: linear-gradient(90deg, #F97316, #FBBF24) !important;
        border-radius: 99px !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #1A1209; }
    ::-webkit-scrollbar-thumb { background: #3D2E1A; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #F97316; }

    /* ── Chat messages ── */
    [data-testid="stChatMessage"] {
        background: rgba(26,18,9,0.6) !important;
        border: 1px solid #3D2E1A !important;
        border-radius: 12px !important;
        backdrop-filter: blur(8px) !important;
    }

    /* ── Multiselect ── */
    .stMultiSelect > div {
        background: #1A1209 !important;
        border: 1px solid #3D2E1A !important;
        border-radius: 10px !important;
    }

    /* ── Radio ── */
    .stRadio label { color: #A89070 !important; font-size: 13px !important; }

    /* ── Slider ── */
    .stSlider [data-testid="stTickBar"] { color: #A89070 !important; }
    </style>
    """, unsafe_allow_html=True)


# ── Simple user store (JSON file) ────────────────────────────
USERS_FILE = Path("users.json")

def load_users():
    if USERS_FILE.exists():
        with open(USERS_FILE) as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


def main():
    load_css()
    # ── Session defaults ──────────────────────────────────────────
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "username" not in st.session_state:
        st.session_state.username = ""

    # ── If already logged in, redirect ───────────────────────────
    if st.session_state.authenticated:
        st.switch_page("pages/1_🗺️_Dashboard.py")

    # ── Hero gradient background ──────────────────────────────────
    st.markdown("""
    <style>
    .stApp {
        background: radial-gradient(ellipse at 20% 50%, rgba(249,115,22,0.06) 0%, transparent 60%),
                    radial-gradient(ellipse at 80% 20%, rgba(234,88,12,0.04) 0%, transparent 50%),
                    #0F0A00;
    }
    </style>
    """, unsafe_allow_html=True)

    # ── Auth UI ───────────────────────────────────────────────────
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center;margin-bottom:0.5rem;">
            <span style="font-size:48px;">🧭</span>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('<div class="brand">NomadOS</div>', unsafe_allow_html=True)
        st.markdown('<div class="brand-sub">Your intelligent travel operations system</div>', unsafe_allow_html=True)

        tab_login, tab_signup = st.tabs(["Sign in", "Create account"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in →")

            if submitted:
                users = load_users()
                if username in users and users[username]["password"] == hash_pw(password):
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.full_name = users[username].get("full_name", username)
                    st.success("Welcome back, explorer! 🌍")
                    st.switch_page("pages/1_🗺️_Dashboard.py")
                else:
                    st.error("Incorrect username or password.")

        with tab_signup:
            with st.form("signup_form"):
                new_full  = st.text_input("Full name")
                new_user  = st.text_input("Username")
                new_email = st.text_input("Email")
                new_pw    = st.text_input("Password", type="password")
                new_pw2   = st.text_input("Confirm password", type="password")
                signup_btn = st.form_submit_button("Create account →")

            if signup_btn:
                users = load_users()
                if not all([new_full, new_user, new_email, new_pw]):
                    st.error("Please fill in all fields.")
                elif new_pw != new_pw2:
                    st.error("Passwords don't match.")
                elif new_user in users:
                    st.error("Username already taken.")
                elif len(new_pw) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    users[new_user] = {
                        "full_name": new_full,
                        "email": new_email,
                        "password": hash_pw(new_pw),
                    }
                    save_users(users)
                    st.session_state.authenticated = True
                    st.session_state.username = new_user
                    st.session_state.full_name = new_full
                    st.success("Account created! Starting your journey… 🚀")
                    st.switch_page("pages/1_🗺️_Dashboard.py")

        st.markdown("""
        <div style="text-align:center;margin-top:1.5rem;font-size:12px;color:#5C4A32;
                    border-top:1px solid #3D2E1A;padding-top:1rem;">
            Demo — username <code style="color:#F97316">demo</code> · password <code style="color:#F97316">demo123</code>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
