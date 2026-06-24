import streamlit as st
import random
import sys
from pathlib import Path
from datetime import datetime, timedelta

def _locate_app_root(start_path):
    for candidate in [start_path, *start_path.parents]:
        if (candidate / "app.py").exists():
            return candidate
    return None

# Try to find project_root from existing variables first
project_root = None
for var_name in ("app_file", "app_path", "notebook_root", "root", "proj_root", "alt_path"):
    if var_name in globals():
        candidate_path = Path(globals()[var_name])
        candidate = candidate_path if candidate_path.is_dir() else candidate_path.parent
        if (candidate / "app.py").exists():
            project_root = candidate
            break

# If not found, try current directory and parents
if project_root is None:
    project_root = _locate_app_root(Path.cwd())

# If not found, and app is available as a package directory, use that
if project_root is None and "app_package" in globals():
    app_package_dir = Path(globals()["app_package"])
    if (app_package_dir / "__init__.py").exists():
        project_root = app_package_dir.parent

load_css = None
if project_root is not None and (project_root / "app.py").exists():
    sys.path.insert(0, str(project_root))
    try:
        from app import load_css
    except Exception:
        load_css = lambda: None
else:
    load_css = lambda: None

st.set_page_config(page_title="Trip Planner · NomadOS", page_icon="🧭", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        st.switch_page("app.py")
    except Exception:
        pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    st.markdown("**Preferences**")
    pace       = st.selectbox("Travel pace", ["Relaxed", "Moderate", "Packed"])
    interests  = st.multiselect("Interests", ["History", "Food", "Nature", "Adventure", "Shopping", "Spiritual", "Art", "Photography"], default=["History", "Food"])
    incl_hotel = st.checkbox("Include hotel check-in/out", value=True)

dest       = st.session_state.get("destination", "Agra")
start_date = st.session_state.get("start_date", "2026-07-01")
end_date   = st.session_state.get("end_date",   "2026-07-07")
budget     = st.session_state.get("budget", "Mid-range (₹10k–30k)")

st.markdown(f'<div class="page-title">🧭 Trip Planner · {dest}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">AI-generated itinerary · {start_date} → {end_date} · {pace} pace</div>', unsafe_allow_html=True)

# ── Activity database ─────────────────────────────────────────
ACTIVITIES = {
    "Agra": {
        "History":     [("Taj Mahal", "The iconic marble mausoleum — go at sunrise", "🕌", 3), ("Agra Fort", "UNESCO World Heritage red sandstone fort", "🏰", 2), ("Fatehpur Sikri", "Ghost Mughal capital 40 km away", "🏛️", 3)],
        "Food":        [("Pinch of Spice", "Award-winning Mughlai cuisine", "🍛", 1.5), ("Mama Chicken", "Famous local street food since 1978", "🍗", 1), ("Sadar Bazaar market food walk", "Try petha, jalebi, and chaat", "🥘", 2)],
        "Shopping":    [("Sadar Bazaar", "Marble inlay work and handicrafts", "🛍️", 2), ("Kinari Bazaar", "Textiles, zari work, and brassware", "🧵", 1.5)],
        "Photography": [("Mehtab Bagh", "Best sunset Taj Mahal photo spot", "📸", 1.5), ("Yamuna Riverside", "Misty dawn reflections", "📸", 1)],
    },
    "Jaipur": {
        "History":     [("Amber Fort", "Hilltop palace with mirror rooms", "🏰", 3), ("City Palace", "Royal family residence open to visitors", "🏛️", 2), ("Jantar Mantar", "UNESCO astronomical observatory", "🔭", 1.5)],
        "Food":        [("1135 AD Restaurant", "Rajasthani royal thali experience", "🍽️", 2), ("Lassiwala", "Iconic shop near Johari Bazaar", "🥛", 0.5), ("Chokhi Dhani", "Village-themed Rajasthani dinner", "🥘", 3)],
        "Shopping":    [("Johari Bazaar", "Gems and jewellery hub", "💎", 2), ("Bapu Bazaar", "Juttis, textiles, and handicrafts", "🛍️", 1.5)],
        "Nature":      [("Nahargarh Fort", "Panoramic city views at sunset", "🌅", 2), ("Amer Wildlife Sanctuary", "Leopards and migratory birds", "🦅", 3)],
    },
    "Goa": {
        "Nature":      [("Dudhsagar Falls", "Spectacular 4-tier waterfall", "💦", 4), ("Bondla Wildlife Sanctuary", "Mini-zoo and nature trails", "🦜", 3)],
        "Food":        [("Fisherman's Wharf", "Fresh seafood by the water", "🦞", 2), ("Thalassa", "Greek-Goan cliff-top restaurant", "🌊", 2), ("Friday Market", "Street food and local vendors", "🥢", 2)],
        "Adventure":   [("Water sports at Baga Beach", "Parasailing, jet-ski, banana boat", "🏄", 3), ("Kayaking in Mandovi", "Mangrove creek kayaking tour", "🛶", 2)],
        "History":     [("Basilica of Bom Jesus", "UNESCO baroque church, St Francis Xavier's tomb", "⛪", 1.5), ("Old Goa Heritage Walk", "Portuguese colonial architecture", "🏛️", 2)],
    },
}

# Generic fallback activities for any destination
GENERIC = {
    "History":     [(f"{dest} Old Town Walk", "Explore heritage streets", "🏛️", 2), (f"{dest} Museum", "Local history and artefacts", "🏺", 1.5)],
    "Food":        [(f"{dest} Food Street", "Local street food tour", "🍜", 1.5), ("Fine dining: regional cuisine", "Best local restaurant", "🍽️", 2)],
    "Nature":      [("Local park & gardens", "Morning walk and birdwatching", "🌿", 1.5), ("Viewpoint sunset", "Panoramic city views", "🌅", 1)],
    "Shopping":    [("Main bazaar", "Local handicrafts and souvenirs", "🛍️", 2), ("Weekend market", "Artisanal goods and textiles", "🧶", 1.5)],
    "Adventure":   [("Cycling tour", "Explore surroundings by cycle", "🚴", 3), ("Trekking trail", "Guided nature trek", "🥾", 3)],
    "Spiritual":   [(f"{dest} temple visit", "Major local temple or shrine", "🛕", 1.5), ("Morning aarti / prayers", "Attend local ceremony", "🙏", 1)],
    "Art":         [("Craft workshops", "Learn local artform", "🎨", 2), ("Gallery walk", "Contemporary and folk art", "🖼️", 1.5)],
    "Photography": [("Sunrise shoot", "Best light for landscape shots", "🌄", 1.5), ("Old town architecture walk", "Heritage textures and colours", "📷", 2)],
}

dest_activities = ACTIVITIES.get(dest, {})
for cat in interests:
    if cat not in dest_activities:
        dest_activities[cat] = GENERIC.get(cat, [])

# ── Build itinerary ───────────────────────────────────────────
start_dt = datetime.strptime(start_date, "%Y-%m-%d")
end_dt   = datetime.strptime(end_date,   "%Y-%m-%d")
num_days = min((end_dt - start_dt).days + 1, 10)

activities_flat = []
for cat in interests:
    activities_flat.extend(dest_activities.get(cat, []))
random.shuffle(activities_flat)

SLOTS_PER_DAY = {"Relaxed": 2, "Moderate": 3, "Packed": 4}
slots = SLOTS_PER_DAY[pace]

TIME_SLOTS = ["Morning (8–11 AM)", "Late morning (11 AM–1 PM)", "Afternoon (2–5 PM)", "Evening (5–8 PM)"]
MEAL_SLOTS = ["Breakfast nearby", "Lunch at leisure", "Dinner at local restaurant"]

with st.spinner("🤖 Building your personalised itinerary…"):
    import time; time.sleep(0.6)

st.success(f"✅ {num_days}-day itinerary generated for {dest} · {pace} pace · Based on: {', '.join(interests)}")

activity_idx = 0
for day_num in range(num_days):
    day_date = start_dt + timedelta(day_num)
    day_label = day_date.strftime("%A, %d %B")

    with st.expander(f"📅 Day {day_num + 1} — {day_label}", expanded=(day_num == 0)):
        if incl_hotel and day_num == 0:
            st.markdown("""
            <div style="background:#1F2E1F;border:0.5px solid #3FB950;border-radius:8px;padding:10px 14px;margin-bottom:10px;font-size:13px;color:#3FB950;">
              🏨 Hotel check-in (recommended 2–3 PM) — settle in and freshen up
            </div>
            """, unsafe_allow_html=True)

        for slot_i in range(slots):
            if activity_idx >= len(activities_flat):
                activity_idx = 0

            act = activities_flat[activity_idx % len(activities_flat)]
            activity_idx += 1
            name, desc, icon, hours = act
            time_label = TIME_SLOTS[slot_i % len(TIME_SLOTS)]

            st.markdown(f"""
            <div class="card" style="margin-bottom:10px;border-left:3px solid #F97316;">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:6px;">
                <div>
                  <div style="font-size:11px;color:#F97316;font-weight:600;margin-bottom:4px;">{time_label}</div>
                  <div style="font-size:15px;font-weight:600;color:#E8DFD0;">{icon} {name}</div>
                  <div style="font-size:13px;color:#A89070;margin-top:3px;">{desc}</div>
                </div>
                <div style="text-align:right;">
                  <div style="font-size:12px;color:#A89070;">⏱ ~{hours}h</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            if slot_i == 1:
                meal = MEAL_SLOTS[day_num % len(MEAL_SLOTS)]
                st.markdown(f"""
                <div style="background:#161B22;border:0.5px solid #21262D;border-radius:8px;padding:8px 14px;
                     margin-bottom:10px;font-size:12px;color:#8B949E;">
                  🍴 {meal}
                </div>
                """, unsafe_allow_html=True)

        if incl_hotel and day_num == num_days - 1:
            st.markdown("""
            <div style="background:#2E1F1F;border:0.5px solid #E24B4A;border-radius:8px;padding:10px 14px;margin-top:6px;font-size:13px;color:#F97583;">
              🏨 Hotel check-out (before 12 PM) — head to station / airport
            </div>
            """, unsafe_allow_html=True)

# ── Export ────────────────────────────────────────────────────
st.divider()
c1, c2 = st.columns(2)
with c1:
    if st.button("📥 Download itinerary (TXT)", use_container_width=True):
        lines = [f"Wandr Itinerary — {dest}\n{'='*40}\n"]
        for d in range(num_days):
            day_date = start_dt + timedelta(d)
            lines.append(f"\nDay {d+1} — {day_date.strftime('%A, %d %B %Y')}")
            lines.append("Activities planned per your selected interests.")
        content = "\n".join(lines)
        st.download_button("⬇️ Confirm download", data=content, file_name=f"wandr_{dest}_itinerary.txt", mime="text/plain")
with c2:
    st.markdown("""
    <div style="font-size:12px;color:#8B949E;padding:10px 0;">
      ℹ️ In production, this itinerary is generated by combining ML crowd predictions,
      weather forecasts, and an LLM (GPT / Gemini) with destination knowledge.
    </div>
    """, unsafe_allow_html=True)
