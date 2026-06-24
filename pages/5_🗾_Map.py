import streamlit as st
import folium
from streamlit_folium import st_folium
import random
import sys
from pathlib import Path

# ensure project root is on sys.path so `from app import load_css` works in notebook
project_dir = None
for var in ("notebook_root", "proj_root", "project_root", "app_path", "app_file", "root", "alt_path"):
    if var in globals():
        p = Path(globals()[var])
        candidate = p if p.is_dir() else p.parent
        project_dir = candidate
        break

if project_dir is None:
    try:
        project_dir = Path(__file__).parent.parent
    except NameError:
        project_dir = Path.cwd()

sys.path.insert(0, str(project_dir))

# Attempt normal import; if that fails, load app.py directly from the tracked paths.
try:
    from app import load_css
except Exception:
    try:
        import importlib.util
        app_file_path = globals().get("app_path") or globals().get("app_file") or (project_dir / "app.py")
        if app_file_path.exists():
            spec = importlib.util.spec_from_file_location("app", str(app_file_path))
            app = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(app)
            load_css = getattr(app, "load_css", lambda: None)
        else:
            # Define a fallback load_css if file doesn't exist
            load_css = lambda: None
    except Exception as e:
        # Fallback: define empty load_css function
        load_css = lambda: None

st.set_page_config(page_title="Map · Wandr", page_icon="🗾", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        st.switch_page("pages/1_🗺️_Dashboard.py")
    except Exception:
        pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    st.markdown("**Map layers**")
    show_hotels     = st.checkbox("Hotels", value=True)
    show_attractions= st.checkbox("Attractions", value=True)
    show_restaurants= st.checkbox("Restaurants", value=True)
    show_route      = st.checkbox("Optimised route", value=False)
    map_style       = st.selectbox("Map style", ["OpenStreetMap", "Stamen Terrain", "CartoDB dark_matter"])

dest = st.session_state.get("destination", "Agra")

DEST_COORDS = {
    "Agra":     (27.1767, 78.0081),
    "Jaipur":   (26.9124, 75.7873),
    "Goa":      (15.2993, 74.1240),
    "Kerala":   (10.8505, 76.2711),
    "Manali":   (32.2396, 77.1887),
    "Mumbai":   (19.0760, 72.8777),
    "Varanasi": (25.3176, 82.9739),
    "Udaipur":  (24.5854, 73.7125),
    "Delhi":    (28.6139, 77.2090),
    "Mysuru":   (12.2958, 76.6394),
    "Lucknow":  (26.8467, 80.9462),
    "Darjeeling":(27.0360, 88.2627),
}
lat, lon = DEST_COORDS.get(dest, (20.5937, 78.9629))

st.markdown(f'<div class="page-title">🗾 Map · {dest}</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Explore hotels, attractions, and restaurants near your destination</div>', unsafe_allow_html=True)

# ── Simulated POI data ────────────────────────────────────────
random.seed(hash(dest) % 999 + 7)

def jitter(base, spread=0.02):
    return base + random.uniform(-spread, spread)

ATTRACTION_NAMES = {
    "Agra":     ["Taj Mahal", "Agra Fort", "Mehtab Bagh", "Itmad-ud-Daulah", "Akbar's Tomb"],
    "Jaipur":   ["Amber Fort", "City Palace", "Hawa Mahal", "Jantar Mantar", "Nahargarh Fort"],
    "Goa":      ["Basilica of Bom Jesus", "Calangute Beach", "Dudhsagar Falls", "Fort Aguada", "Anjuna Beach"],
    "Manali":   ["Rohtang Pass", "Solang Valley", "Hadimba Temple", "Old Manali", "Beas River"],
    "Mumbai":   ["Gateway of India", "Marine Drive", "Elephanta Caves", "Juhu Beach", "Dharavi"],
}
attractions = ATTRACTION_NAMES.get(dest, [f"{dest} Attraction {i}" for i in range(1, 6)])

hotel_names = [f"Hotel {chr(65+i)} — {dest}" for i in range(4)]
restaurant_names = [f"Restaurant {chr(65+i)} — Local cuisine" for i in range(4)]

# ── Build map ─────────────────────────────────────────────────
tiles_map = {
    "OpenStreetMap": "OpenStreetMap",
    "Stamen Terrain": "Stamen Terrain",
    "CartoDB dark_matter": "CartoDB dark_matter",
}

m = folium.Map(location=[lat, lon], zoom_start=13, tiles=tiles_map.get(map_style, "OpenStreetMap"))

# Destination pin
folium.Marker(
    [lat, lon],
    popup=f"<b>{dest}</b><br>Your destination",
    tooltip=dest,
    icon=folium.Icon(color="red", icon="star", prefix="fa")
).add_to(m)

# Hotels
if show_hotels:
    hotel_group = folium.FeatureGroup(name="Hotels")
    for name in hotel_names:
        folium.Marker(
            [jitter(lat), jitter(lon)],
            popup=f"<b>{name}</b><br>★ {round(random.uniform(3.5, 4.9), 1)} · ₹{random.randint(2000, 12000)}/night",
            tooltip=name,
            icon=folium.Icon(color="blue", icon="bed", prefix="fa")
        ).add_to(hotel_group)
    hotel_group.add_to(m)

# Attractions
if show_attractions:
    attr_group = folium.FeatureGroup(name="Attractions")
    for name in attractions:
        folium.Marker(
            [jitter(lat, 0.03), jitter(lon, 0.03)],
            popup=f"<b>{name}</b><br>Top-rated attraction",
            tooltip=name,
            icon=folium.Icon(color="green", icon="camera", prefix="fa")
        ).add_to(attr_group)
    attr_group.add_to(m)

# Restaurants
if show_restaurants:
    rest_group = folium.FeatureGroup(name="Restaurants")
    for name in restaurant_names:
        folium.Marker(
            [jitter(lat, 0.015), jitter(lon, 0.015)],
            popup=f"<b>{name}</b><br>★ {round(random.uniform(3.8, 4.8), 1)} · ₹{random.randint(300, 1500)} avg",
            tooltip=name,
            icon=folium.Icon(color="orange", icon="cutlery", prefix="fa")
        ).add_to(rest_group)
    rest_group.add_to(m)

# Route
if show_route:
    route_pts = [[jitter(lat, 0.02), jitter(lon, 0.02)] for _ in range(5)]
    route_pts.insert(0, [lat, lon])
    folium.PolyLine(route_pts, color="#58A6FF", weight=3, opacity=0.8,
                    tooltip="AI-optimised route").add_to(m)

folium.LayerControl().add_to(m)

# ── Render ────────────────────────────────────────────────────
map_data = st_folium(m, width="100%", height=500)

# ── Legend ────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.markdown('<div class="card" style="text-align:center;"><span style="color:#E24B4A;">📍</span> <span style="font-size:13px;">Destination</span></div>', unsafe_allow_html=True)
c2.markdown('<div class="card" style="text-align:center;"><span style="color:#58A6FF;">🏨</span> <span style="font-size:13px;">Hotels</span></div>', unsafe_allow_html=True)
c3.markdown('<div class="card" style="text-align:center;"><span style="color:#3FB950;">📸</span> <span style="font-size:13px;">Attractions</span></div>', unsafe_allow_html=True)
c4.markdown('<div class="card" style="text-align:center;"><span style="color:#EF9F27;">🍴</span> <span style="font-size:13px;">Restaurants</span></div>', unsafe_allow_html=True)

st.markdown("""
<div style="font-size:11px;color:#484F58;margin-top:12px;">
  🗺️ Map powered by OpenStreetMap + Folium. In production, overlays are fetched live from
  Google Places API and OpenStreetMap Nominatim. Route optimisation uses OR-Tools / OSRM.
</div>
""", unsafe_allow_html=True)
