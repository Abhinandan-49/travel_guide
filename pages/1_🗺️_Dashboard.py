import streamlit as st
import sys, json
from pathlib import Path
from datetime import date, timedelta

proj_root = (Path(__file__).parent.parent if "__file__" in globals() else Path.cwd())
sys.path.append(str(proj_root))
try:
    from app import load_css
except Exception:
    load_css = lambda: None

st.set_page_config(page_title="Dashboard · NomadOS", page_icon="🧭", layout="wide")
load_css()

# ── Auth guard ────────────────────────────────────────────────
try:
    session = st.session_state
except Exception:
    session = None

if session is None:
    pass
else:
    if not session.get("authenticated"):
        try:
            st.switch_page("app.py")
        except Exception:
            pass

username  = st.session_state.get("username", "Traveller")
full_name = st.session_state.get("full_name", username)

# ── Sidebar nav ───────────────────────────────────────────────
with st.sidebar:
    avatar_initial = (
        full_name[0].upper()
        if full_name
        else username[0].upper()
        if username
        else "N"
    )
    display_name = full_name or username or "Traveller"
    handle = username or "nomad"

    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:12px;padding:0.5rem 0 1.5rem;">
      <div style="width:40px;height:40px;border-radius:50%;
           background:linear-gradient(135deg,#F97316,#EA580C);
           display:flex;align-items:center;justify-content:center;
           font-family:'Playfair Display',serif;font-size:17px;
           color:#0F0A00;font-weight:600;box-shadow:0 0 12px rgba(249,115,22,0.3);">
        {avatar_initial}
      </div>
      <div>
        <div style="font-size:14px;font-weight:600;color:#E8DFD0;">{display_name}</div>
        <div style="font-size:12px;color:#A89070;">@{handle}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""<div style="font-size:10px;letter-spacing:0.1em;text-transform:uppercase;
        color:#5C4A32;font-weight:600;margin-bottom:0.5rem;">Navigation</div>""",
        unsafe_allow_html=True)
    st.page_link("pages/1_🗺️_Dashboard.py",       label="🗺️  Dashboard")
    st.page_link("pages/2_🏨_Hotels.py",           label="🏨  Hotel Search")
    st.page_link("pages/3_🌤️_Weather.py",          label="🌤️  Weather")
    st.page_link("pages/4_🧭_Trip_Planner.py",     label="🧭  Trip Planner")
    st.page_link("pages/5_🗾_Map.py",              label="🗾  Map")
    st.page_link("pages/6_⭐_Reviews.py",           label="⭐  Reviews")
    st.page_link("pages/7_📊_Analytics.py",        label="📊  Analytics")
    st.page_link("pages/8_🤖_AI_Assistant.py",     label="🤖  AI Assistant")

    st.markdown("""<div style="font-size:10px;letter-spacing:0.1em;text-transform:uppercase;
        color:#5C4A32;font-weight:600;margin-top:1rem;margin-bottom:0.5rem;">Tools</div>""",
        unsafe_allow_html=True)
    st.page_link("pages/9_💱_Currency.py",         label="💱  Currency Converter")
    st.page_link("pages/10_✅_Checklist.py",       label="✅  Travel Checklist")
    st.page_link("pages/11_🖼️_Gallery.py",         label="🖼️  Photo Gallery")

    st.divider()
    if st.button("Sign out", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = ""
        st.switch_page("app.py")

# ── Trip setup panel ──────────────────────────────────────────
DESTINATIONS = [
    "Agra", "Jaipur", "Varanasi", "Mumbai", "Goa", "Kerala",
    "Manali", "Rishikesh", "Udaipur", "Delhi", "Mysuru", "Hampi",
    "Darjeeling", "Ooty", "Coorg", "Lucknow", "Khajuraho", "Ajanta"
]

CITIES = [
    "Lucknow", "Delhi", "Mumbai", "Bangalore", "Chennai",
    "Kolkata", "Hyderabad", "Pune", "Ahmedabad", "Surat"
]

has_trip = st.session_state.get("trip_set", False)

if not has_trip:
    # Hero header
    st.markdown("""
    <div style="text-align:center;padding:3rem 1rem 2rem;">
        <div style="font-size:48px;margin-bottom:1rem;">✈️</div>
        <div class="page-title" style="font-size:2.4rem;text-align:center;">
            Where to next?
        </div>
        <div class="page-sub" style="text-align:center;font-size:16px;">
            Tell us your destination — NomadOS handles the rest.
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown("""
        <div style="background:rgba(26,18,9,0.6);border:1px solid #3D2E1A;
             border-radius:16px;padding:1.5rem 2rem;backdrop-filter:blur(8px);">
        </div>
        """, unsafe_allow_html=True)

        with st.form("trip_form"):
            c1, c2 = st.columns(2)
            with c1:
                origin = st.selectbox("🏠 Travelling from", CITIES)
                destination = st.selectbox("📍 Destination", DESTINATIONS)
            with c2:
                start_date = st.date_input("🛫 Departure date", date.today() + timedelta(days=7))
                end_date   = st.date_input("🛬 Return date",    date.today() + timedelta(days=14))

            c3, c4 = st.columns(2)
            with c3:
                travellers = st.number_input("👥 Travellers", 1, 20, 2)
            with c4:
                budget = st.selectbox("💰 Budget range", ["Budget (< ₹10k)", "Mid-range (₹10k–30k)", "Luxury (> ₹30k)"])

            go = st.form_submit_button("🚀  Launch my trip", use_container_width=True)

    if go:
        if end_date <= start_date:
            st.error("Return date must be after departure date.")
        else:
            st.session_state.trip_set      = True
            st.session_state.origin        = origin
            st.session_state.destination   = destination
            st.session_state.start_date    = str(start_date)
            st.session_state.end_date      = str(end_date)
            st.session_state.travellers    = travellers
            st.session_state.budget        = budget
            st.session_state.num_days      = (end_date - start_date).days
            st.rerun()

else:
    dest    = st.session_state.destination
    origin  = st.session_state.origin
    days    = st.session_state.num_days
    people  = st.session_state.travellers
    budget  = st.session_state.budget

    # ── Header ───────────────────────────────────────────────
    c_head, c_reset = st.columns([5, 1])
    with c_head:
        st.markdown(f"""
        <div style="margin-bottom:0.25rem;">
            <span style="font-size:11px;letter-spacing:0.1em;text-transform:uppercase;
                color:#F97316;font-weight:600;">Active Trip</span>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f'<div class="page-title">✈️ {origin} → {dest}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="page-sub">{st.session_state.start_date} → {st.session_state.end_date} &nbsp;·&nbsp; {days} days &nbsp;·&nbsp; {people} traveller{"s" if people > 1 else ""} &nbsp;·&nbsp; {budget}</div>', unsafe_allow_html=True)
    with c_reset:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("✏️ Change"):
            st.session_state.trip_set = False
            st.rerun()

    # ── Quick stats ───────────────────────────────────────────
    import random
    crowd_level   = random.choice(["🟢 Low", "🟡 Moderate", "🔴 High"])
    est_cost      = random.randint(8, 45) * 1000
    weather_temp  = random.randint(22, 38)
    top_rating    = round(random.uniform(4.0, 4.9), 1)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Crowd Level",      crowd_level)
    m2.metric("Est. Trip Cost",   f"₹{est_cost:,}")
    m3.metric("Avg Temperature",  f"{weather_temp}°C")
    m4.metric("Top Hotel Rating", f"★ {top_rating}")

    st.divider()

    # ── Feature cards ─────────────────────────────────────────
    st.markdown('<div class="section-label">Explore your trip</div>', unsafe_allow_html=True)

    cards = [
        ("🏨", "Hotels",          "Browse & book stays",        "pages/2_🏨_Hotels.py"),
        ("🌤️", "Weather",         "Forecast for your dates",    "pages/3_🌤️_Weather.py"),
        ("🧭", "Trip Planner",    "AI-built day-by-day plan",   "pages/4_🧭_Trip_Planner.py"),
        ("🗾", "Map",             "Explore on the map",         "pages/5_🗾_Map.py"),
        ("⭐", "Reviews",         "What travellers say",        "pages/6_⭐_Reviews.py"),
        ("📊", "Analytics",       "Travel trends & budget",     "pages/7_📊_Analytics.py"),
        ("🤖", "AI Assistant",    "Chat with your guide",       "pages/8_🤖_AI_Assistant.py"),
    ]

    cols = st.columns(4)
    for i, (icon, title, desc, page) in enumerate(cards):
        with cols[i % 4]:
            st.markdown(f"""
            <div class="card" style="margin-bottom:12px;min-height:120px;cursor:pointer;">
              <div style="font-size:28px;margin-bottom:10px;">{icon}</div>
              <div style="font-size:14px;font-weight:600;color:#E8DFD0;margin-bottom:4px;">{title}</div>
              <div style="font-size:12px;color:#A89070;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)
            st.page_link(page, label=f"Open →", use_container_width=True)

    # ── Tools row ─────────────────────────────────────────────
    st.markdown('<div class="section-label" style="margin-top:1rem;">Travel tools</div>', unsafe_allow_html=True)
    tool_cols = st.columns(3)
    tools = [
        ("💱", "Currency Converter", "Convert INR instantly",  "pages/9_💱_Currency.py"),
        ("✅", "Travel Checklist",   "Pack smarter",           "pages/10_✅_Checklist.py"),
        ("🖼️", "Photo Gallery",      "Destination inspiration","pages/11_🖼️_Gallery.py"),
    ]
    for i, (icon, title, desc, page) in enumerate(tools):
        with tool_cols[i]:
            st.markdown(f"""
            <div class="card" style="margin-bottom:12px;border-color:rgba(249,115,22,0.2);">
              <div style="font-size:24px;margin-bottom:8px;">{icon}</div>
              <div style="font-size:14px;font-weight:600;color:#F97316;margin-bottom:4px;">{title}</div>
              <div style="font-size:12px;color:#A89070;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)
            st.page_link(page, label=f"Open →", use_container_width=True)

    # ── Quick facts ────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-label">Local knowledge · ' + dest + '</div>', unsafe_allow_html=True)

    DESTINATION_FACTS = {
        "Agra":      ["Home of the Taj Mahal, best visited at sunrise", "Agra Fort is a UNESCO World Heritage Site", "Try petha — a local sweet delicacy"],
        "Jaipur":    ["Known as the Pink City for its rose-painted old town", "Amber Fort offers stunning hilltop views", "Best bazaars for block-printed textiles in India"],
        "Goa":       ["Over 50 beaches ranging from party hubs to quiet coves", "Spice plantations offer guided tours year-round", "Portuguese architecture dots the heritage quarter"],
        "Mumbai":    ["Gateway of India is the iconic waterfront landmark", "Street food capital — don't miss vada pav", "Dharavi is one of Asia's largest urban villages"],
        "Kerala":    ["Backwater houseboat trips are a must", "Ayurvedic wellness retreats are world-class", "Best time to visit: October to February"],
        "Manali":    ["Gateway to Rohtang Pass and Lahaul valley", "Adventure capital: rafting, paragliding, skiing", "Solang Valley is spectacular in winter snow"],
        "Varanasi":  ["One of the oldest living cities in the world", "Ganga Aarti at Dashashwamedh Ghat is unmissable", "Sunrise boat ride on the Ganges is iconic"],
        "Udaipur":   ["City of Lakes — Lake Pichola is the crown jewel", "City Palace is one of the largest palace complexes in India", "Bharatiya Lok Kala Mandal showcases Rajasthan folk arts"],
    }
    facts = DESTINATION_FACTS.get(dest, [
        f"{dest} has rich cultural heritage and local cuisine",
        "Check local festivals calendar before visiting",
        "Carry cash — smaller towns may have limited ATM access"
    ])

    fc1, fc2, fc3 = st.columns(3)
    for col, fact in zip([fc1, fc2, fc3], facts):
        with col:
            st.markdown(f"""
            <div class="card">
              <div style="font-size:18px;margin-bottom:8px;">💡</div>
              <div style="font-size:13px;color:#C9C0B0;line-height:1.7;">{fact}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Emergency contacts ────────────────────────────────────
    with st.expander("🚨 Emergency contacts"):
        ec1, ec2, ec3, ec4 = st.columns(4)
        ec1.info("**Police**\n112")
        ec2.info("**Ambulance**\n108")
        ec3.info("**Tourist Helpline**\n1363")
        ec4.info("**Fire**\n101")
