import streamlit as st
import sys
from pathlib import Path

proj_root = (Path(__file__).parent.parent if "__file__" in globals() else Path.cwd())
sys.path.append(str(proj_root))
try:
    from app import load_css
except Exception:
    load_css = lambda: None

st.set_page_config(page_title="Gallery · NomadOS", page_icon="🖼️", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        st.switch_page("app.py")
    except Exception:
        pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    st.markdown('<div style="font-size:12px;color:#A89070;">Photos from Unsplash — free to use. Click ❤️ to save favourites.</div>', unsafe_allow_html=True)

dest = st.session_state.get("destination", "India")

st.markdown(f'<div class="page-title">🖼️ Photo Gallery · {dest}</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Destination inspiration · Curated photography</div>', unsafe_allow_html=True)

# ── Photo database (Unsplash embed links, no API key needed) ──
GALLERY = {
    "Agra": [
        {"url": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=600&q=80", "title": "Taj Mahal at Dawn", "cat": "Architecture", "credit": "Sylwia Bartyzel"},
        {"url": "https://images.unsplash.com/photo-1548013146-72479768bada?w=600&q=80", "title": "Taj Mahal Reflection", "cat": "Architecture", "credit": "Jovyn Chamb"},
        {"url": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80", "title": "Agra Street Market", "cat": "Culture", "credit": "Rahul Shinde"},
        {"url": "https://images.unsplash.com/photo-1593693397690-362cb9666fc2?w=600&q=80", "title": "Mughal Gardens", "cat": "Nature", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1567157577867-05ccb1388e66?w=600&q=80", "title": "Indian Street Food", "cat": "Food", "credit": "Raman Bhardwaj"},
        {"url": "https://images.unsplash.com/photo-1599814516357-0c21a073ceb7?w=600&q=80", "title": "Agra Fort Walls", "cat": "Architecture", "credit": "Unsplash"},
    ],
    "Jaipur": [
        {"url": "https://images.unsplash.com/photo-1477587458883-47145ed6979e?w=600&q=80", "title": "Amber Fort at Sunset", "cat": "Architecture", "credit": "Aniket Deole"},
        {"url": "https://images.unsplash.com/photo-1599661046289-e31897846e41?w=600&q=80", "title": "Hawa Mahal", "cat": "Architecture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1524230572899-a752b3835840?w=600&q=80", "title": "Rajasthan Desert Dunes", "cat": "Nature", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1559811919-9b4f8a56e38b?w=600&q=80", "title": "Pink City Bazaar", "cat": "Culture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1567157577867-05ccb1388e66?w=600&q=80", "title": "Rajasthani Dal Bati", "cat": "Food", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1589308078059-be1415eab4c3?w=600&q=80", "title": "City Palace Jaipur", "cat": "Architecture", "credit": "Unsplash"},
    ],
    "Goa": [
        {"url": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600&q=80", "title": "Goa Beach Sunset", "cat": "Nature", "credit": "Sasha • Stories"},
        {"url": "https://images.unsplash.com/photo-1559308928-c1cd7e10b8b5?w=600&q=80", "title": "Beach Shack Vibes", "cat": "Culture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1580060839134-75a5edca2e99?w=600&q=80", "title": "Goa Sea Food Platter", "cat": "Food", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1583212292454-1fe6229603b7?w=600&q=80", "title": "Portuguese Church Goa", "cat": "Architecture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1596895111956-bf1cf0599ce5?w=600&q=80", "title": "Dudhsagar Waterfall", "cat": "Nature", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1595956553066-fe24a8c33395?w=600&q=80", "title": "Goa Night Market", "cat": "Culture", "credit": "Unsplash"},
    ],
    "Manali": [
        {"url": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80", "title": "Himalayan Snow Peaks", "cat": "Nature", "credit": "Joshua Earle"},
        {"url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80", "title": "Mountain Valley Vista", "cat": "Nature", "credit": "Samuel Ferrara"},
        {"url": "https://images.unsplash.com/photo-1544735716-392fe2489ffa?w=600&q=80", "title": "Rohtang Pass Snow", "cat": "Nature", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1609766857823-be1085023bd1?w=600&q=80", "title": "Himalayan Village", "cat": "Culture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1506197603052-3cc9c3a201bd?w=600&q=80", "title": "Alpine Forest Trek", "cat": "Nature", "credit": "Simon English"},
        {"url": "https://images.unsplash.com/photo-1586348943529-beaae6c28db9?w=600&q=80", "title": "Solang Valley Cable Car", "cat": "Architecture", "credit": "Unsplash"},
    ],
    "Kerala": [
        {"url": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80", "title": "Alleppey Backwaters", "cat": "Nature", "credit": "Sasha • Stories"},
        {"url": "https://images.unsplash.com/photo-1580060839134-75a5edca2e99?w=600&q=80", "title": "Kerala Cuisine", "cat": "Food", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&q=80", "title": "Kathakali Performance", "cat": "Culture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=600&q=80", "title": "Munnar Tea Gardens", "cat": "Nature", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80", "title": "Kerala Houseboat", "cat": "Culture", "credit": "Unsplash"},
        {"url": "https://images.unsplash.com/photo-1565073182887-6bcefbe225b1?w=600&q=80", "title": "Varkala Cliff Beach", "cat": "Nature", "credit": "Unsplash"},
    ],
}

# Default gallery for unlisted destinations
DEFAULT_GALLERY = [
    {"url": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=600&q=80", "title": "India Heritage", "cat": "Architecture", "credit": "Unsplash"},
    {"url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80", "title": "Mountain Landscape", "cat": "Nature", "credit": "Samuel Ferrara"},
    {"url": "https://images.unsplash.com/photo-1567157577867-05ccb1388e66?w=600&q=80", "title": "Indian Street Food", "cat": "Food", "credit": "Unsplash"},
    {"url": "https://images.unsplash.com/photo-1559308928-c1cd7e10b8b5?w=600&q=80", "title": "Local Culture", "cat": "Culture", "credit": "Unsplash"},
    {"url": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600&q=80", "title": "Scenic Vista", "cat": "Nature", "credit": "Unsplash"},
    {"url": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=600&q=80", "title": "Indian Architecture", "cat": "Architecture", "credit": "Unsplash"},
]

photos = GALLERY.get(dest, DEFAULT_GALLERY)

# ── Favourites init ───────────────────────────────────────────
if "fav_photos" not in st.session_state:
    st.session_state.fav_photos = set()

# ── Filter tabs ───────────────────────────────────────────────
categories = ["All"] + sorted(set(p["cat"] for p in photos))
cat_tab = st.radio("Category", categories, horizontal=True, label_visibility="collapsed")

filtered = photos if cat_tab == "All" else [p for p in photos if p["cat"] == cat_tab]

# ── Stats row ─────────────────────────────────────────────────
col_s1, col_s2, col_s3 = st.columns(3)
col_s1.metric("Total Photos", len(photos))
col_s2.metric("Category", cat_tab)
col_s3.metric("❤️ Favourites", len(st.session_state.fav_photos))

st.divider()

# ── Photo grid ────────────────────────────────────────────────
n_cols = 3
rows = [filtered[i:i+n_cols] for i in range(0, len(filtered), n_cols)]

for row in rows:
    cols = st.columns(n_cols)
    for col, photo in zip(cols, row):
        with col:
            is_fav = photo["title"] in st.session_state.fav_photos
            fav_icon = "❤️" if is_fav else "🤍"
            cat_color = {
                "Architecture": "#F97316",
                "Nature":       "#4ADE80",
                "Food":         "#FBBF24",
                "Culture":      "#A78BFA",
            }.get(photo["cat"], "#A89070")

            st.markdown(f"""
            <div class="card" style="padding:0;overflow:hidden;margin-bottom:1rem;">
              <div style="position:relative;">
                <img src="{photo['url']}" 
                     style="width:100%;height:200px;object-fit:cover;display:block;"
                     onerror="this.src='https://via.placeholder.com/600x400/1A1209/F97316?text=Photo'"/>
                <div style="position:absolute;top:8px;left:8px;
                     background:rgba(15,10,0,0.7);backdrop-filter:blur(4px);
                     border-radius:99px;padding:3px 10px;
                     font-size:11px;font-weight:600;color:{cat_color};">
                  {photo['cat']}
                </div>
              </div>
              <div style="padding:0.85rem 1rem;">
                <div style="font-size:14px;font-weight:600;color:#E8DFD0;margin-bottom:4px;">
                  {photo['title']}
                </div>
                <div style="font-size:11px;color:#5C4A32;">📷 {photo['credit']}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"{fav_icon} {'Saved' if is_fav else 'Save'}", key=f"fav_{photo['title']}", use_container_width=True):
                if is_fav:
                    st.session_state.fav_photos.discard(photo["title"])
                else:
                    st.session_state.fav_photos.add(photo["title"])
                st.rerun()

# ── Favourites section ────────────────────────────────────────
if st.session_state.fav_photos:
    st.divider()
    st.markdown('<div class="section-label">❤️ Your saved photos</div>', unsafe_allow_html=True)
    fav_photos_list = [p for p in photos if p["title"] in st.session_state.fav_photos]
    fav_cols = st.columns(min(4, len(fav_photos_list)))
    for col, photo in zip(fav_cols, fav_photos_list):
        with col:
            st.markdown(f"""
            <div style="border-radius:10px;overflow:hidden;border:2px solid rgba(249,115,22,0.4);">
              <img src="{photo['url']}" 
                   style="width:100%;height:100px;object-fit:cover;display:block;"/>
            </div>
            <div style="font-size:11px;color:#A89070;text-align:center;margin-top:4px;">{photo['title']}</div>
            """, unsafe_allow_html=True)

st.markdown("""
<div style="font-size:11px;color:#5C4A32;margin-top:2rem;text-align:center;">
  📸 All photos from Unsplash · Free to use under Unsplash License
</div>
""", unsafe_allow_html=True)
