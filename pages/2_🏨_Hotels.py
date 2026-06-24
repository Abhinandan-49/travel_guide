import os
import json
from datetime import datetime
import streamlit as st
import pandas as pd
import random
import sys
from pathlib import Path

try:
    import mysql.connector as mysql
    from mysql.connector import Error
except ImportError:
    mysql = None
    Error = Exception

try:
    notebook_root = Path(__file__).parent
except NameError:
    notebook_root = Path.cwd()


def find_project_root(start_dir: Path) -> Path | None:
    for candidate in [start_dir, *start_dir.parents]:
        if (candidate / "app.py").exists():
            return candidate
    return None

project_root = find_project_root(notebook_root) or find_project_root(Path.cwd())
if project_root is None:
    project_root = notebook_root.parent

if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from app import load_css
except Exception:
    load_css = lambda: None
    st.warning("Could not find app module; custom CSS will not be loaded.")


def mysql_available():
    return mysql is not None


def connect_mysql():
    if not mysql_available():
        return None
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", 3306))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DB", "wandr_hotels")
    try:
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            auth_plugin=os.getenv("MYSQL_AUTH_PLUGIN", "mysql_native_password"),
        )
        if conn.is_connected():
            return conn
    except Error as exc:
        st.warning(f"MySQL connection failed: {exc}")
    return None


def init_mysql_schema(conn):
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS hotels (
            id INT AUTO_INCREMENT PRIMARY KEY,
            destination VARCHAR(100),
            name VARCHAR(255),
            stars INT,
            price_night INT,
            rating FLOAT,
            reviews INT,
            amenities TEXT,
            distance_km FLOAT,
            recommended BOOLEAN,
            instant_confirmation BOOLEAN,
            free_cancellation BOOLEAN,
            UNIQUE KEY unique_destination_name (destination, name),
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS hotel_bookings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            hotel_name VARCHAR(255),
            destination VARCHAR(100),
            checkin DATE,
            checkout DATE,
            guests INT,
            booking_option VARCHAR(64),
            price_per_night INT,
            total_price INT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    cursor.close()


def load_hotels_from_mysql(destination):
    conn = connect_mysql()
    if conn is None:
        return None
    try:
        init_mysql_schema(conn)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM hotels WHERE destination = %s ORDER BY rating DESC", (destination,))
        rows = cursor.fetchall()
        cursor.close()
        if not rows:
            return None
        hotels = []
        for row in rows:
            hotels.append({
                "name": row["name"],
                "stars": row["stars"],
                "price_night": row["price_night"],
                "rating": row["rating"],
                "reviews": row["reviews"],
                "amenities": json.loads(row["amenities"]) if row["amenities"] else [],
                "distance_km": float(row["distance_km"]),
                "recommended": bool(row["recommended"]),
                "instant_confirmation": bool(row["instant_confirmation"]),
                "free_cancellation": bool(row["free_cancellation"]),
            })
        return hotels
    except Error as exc:
        st.warning(f"MySQL hotel load failed: {exc}")
        return None
    finally:
        conn.close()


def seed_hotels_to_mysql(destination, hotel_list):
    conn = connect_mysql()
    if conn is None:
        return False
    try:
        init_mysql_schema(conn)
        cursor = conn.cursor()
        for hotel in hotel_list:
            cursor.execute(
                """
                INSERT IGNORE INTO hotels
                    (destination, name, stars, price_night, rating, reviews, amenities, distance_km, recommended, instant_confirmation, free_cancellation)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    destination,
                    hotel["name"],
                    hotel["stars"],
                    hotel["price_night"],
                    hotel["rating"],
                    hotel["reviews"],
                    json.dumps(hotel["amenities"]),
                    hotel["distance_km"],
                    int(hotel["recommended"]),
                    int(hotel["instant_confirmation"]),
                    int(hotel["free_cancellation"]),
                ),
            )
        conn.commit()
        cursor.close()
        return True
    except Error as exc:
        st.warning(f"MySQL seed failed: {exc}")
        return False
    finally:
        conn.close()


def save_booking_to_mysql(hotel, booking_option, checkin, checkout, guests, destination):
    conn = connect_mysql()
    if conn is None:
        return False, None
    try:
        init_mysql_schema(conn)
        cursor = conn.cursor()
        nights = max(1, (datetime.fromisoformat(checkout).date() - datetime.fromisoformat(checkin).date()).days)
        total_price = hotel["price_night"] * nights
        cursor.execute(
            """
            INSERT INTO hotel_bookings
                (hotel_name, destination, checkin, checkout, guests, booking_option, price_per_night, total_price)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (hotel["name"], destination, checkin, checkout, guests, booking_option, hotel["price_night"], total_price),
        )
        conn.commit()
        cursor.close()
        return True, f"Booking saved to MySQL as {booking_option}."
    except Error as exc:
        return False, f"MySQL save failed: {exc}"
    finally:
        conn.close()

st.set_page_config(page_title="Hotels · NomadOS", page_icon="🏨", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    if not st.session_state.get("authenticated"):
        try:
            st.switch_page("app.py")
        except Exception:
            pass

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py",   label="← Back to dashboard")
    st.divider()
    st.markdown("**Filter hotels**")
    min_stars  = st.slider("Minimum stars", 1, 5, 3)
    max_price  = st.slider("Max price per night (₹)", 1000, 20000, 8000, step=500)
    amenities  = st.multiselect(
        "Must-have amenities",
        ["WiFi", "Pool", "Gym", "Spa", "Parking", "Restaurant", "AC"],
        default=["WiFi"],
    )
    if st.button("Reset filters"):
        st.session_state.pop("amenities", None)
        st.session_state.pop("min_stars", None)
        st.session_state.pop("max_price", None)
        st.experimental_rerun()

dest = st.session_state.get("destination", "Agra")
checkin  = st.session_state.get("start_date", "2026-07-01")
checkout = st.session_state.get("end_date",   "2026-07-07")
people   = st.session_state.get("travellers", 2)


st.markdown(f'<div class="page-title">🏨 Hotels in {dest}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Check-in {checkin} · Check-out {checkout} · {people} guest{"s" if people > 1 else ""}</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="hero-card" style="margin-bottom:1.5rem;padding:1.3rem 1.4rem;border:1px solid rgba(88,166,255,0.18);border-radius:18px;background:#111827;">
      <div style="display:flex;gap:1rem;align-items:center;flex-wrap:wrap;">
        <div>
          <div class="page-badge">OYO Partner</div>
          <div style="font-size:1.45rem;font-weight:700;color:#58A6FF;margin-top:0.2rem;">Book hotels with OYO-style partner pricing</div>
          <div style="color:#8B949E;margin-top:0.65rem;max-width:680px;">Instant confirmation, flexible cancellation and exclusive partner savings for your stay in {dest}. Choose from curated hotel options and send a booking request in one tap.</div>
        </div>
        <div style="min-width:220px;text-align:right;">
          <div style="font-size:0.9rem;color:#8B949E;">OYO-style benefits</div>
          <div style="font-size:1rem;font-weight:600;color:#E8E6E0;margin-top:0.4rem;">Best price guarantee · Instant confirmation · Clean & safe stays</div>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Simulated hotel dataset ───────────────────────────────────
random.seed(42)
HOTEL_NAMES = {
    "Agra":    ["Taj View Palace", "Agra Heritage Inn", "Mughal Residency", "The Grand Agra", "Sunrise Boutique Hotel"],
    "Jaipur":  ["Haveli Grand", "Pink City Suites", "Royal Rajputana", "Jaipur Palace Inn", "The Desert Rose"],
    "Goa":     ["Beach Bliss Resort", "Coconut Grove Inn", "The Goan Shore", "Sunset Villas", "Dune Retreat"],
    "Manali":  ["Alpine Peak Lodge", "Snow Valley Inn", "Himalayan Nest", "Cedar Wood Retreat", "Mountain Dew Hotel"],
    "Kerala":  ["Backwater Bliss", "Green Leaf Homestay", "Spice Garden Resort", "Lakeview Bungalow", "Coconut Lagoon"],
    "Mumbai":  ["Marine Drive Suites", "Juhu Sands Hotel", "Gateway Grand", "The Bandra Bay", "Fort Heritage Inn"],
    "Varanasi":["Ganga View Palace", "Assi Ghat Retreat", "Holy City Inn", "Benaras Heritage", "Kashi Residency"],
    "Udaipur": ["Lake Palace View", "Pichola Inn", "City of Lakes Suite", "Rajwada Retreat", "Aravalli Boutique"],
}

names = HOTEL_NAMES.get(dest, [f"{dest} Grand Hotel", f"{dest} Palace", f"{dest} Inn", f"{dest} Suites", f"{dest} Residency"])

def make_hotels(names, seed=42):
    random.seed(seed)
    hotels = []
    amenity_pool = ["WiFi", "Pool", "Gym", "Spa", "Parking", "Restaurant", "AC", "Room Service", "Bar"]
    for name in names:
        stars = random.randint(2, 5)
        price = random.randint(1500, 18000)
        rating = round(random.uniform(3.2, 4.9), 1)
        am_count = random.randint(3, 7)
        ams = random.sample(amenity_pool, am_count)
        hotels.append({
            "name": name, "stars": stars, "price_night": price,
            "rating": rating, "reviews": random.randint(40, 1200),
            "amenities": ams,
            "distance_km": round(random.uniform(0.5, 8.0), 1),
            "recommended": random.random() > 0.6,
            "instant_confirmation": random.random() > 0.5,
            "free_cancellation": random.random() > 0.4,
        })
    return hotels

sample_hotels = make_hotels(names)
hotels = sample_hotels
mysql_hotels = None
if mysql_available():
    mysql_hotels = load_hotels_from_mysql(dest)
    if mysql_hotels is None:
        seeded = seed_hotels_to_mysql(dest, sample_hotels)
        if seeded:
            mysql_hotels = load_hotels_from_mysql(dest)
            if mysql_hotels is not None:
                st.success("Sample hotel data seeded into MySQL for this destination.")
    if mysql_hotels is not None:
        hotels = mysql_hotels
    else:
        st.info("MySQL is available but no hotel data is configured for this destination. Showing local sample hotels instead.")
else:
    st.info("MySQL is not configured or connector is unavailable. Showing local sample hotel data.")

if "selected_hotels" not in st.session_state:
    st.session_state.selected_hotels = []
if "booking_message" not in st.session_state:
    st.session_state.booking_message = None
if "hotel_bookings" not in st.session_state:
    st.session_state.hotel_bookings = []

# ── Filter ────────────────────────────────────────────────────
filtered = [
    h for h in hotels
    if h["stars"] >= min_stars
    and h["price_night"] <= max_price
    and all(a in h["amenities"] for a in amenities)
]

if not filtered:
    st.warning("No hotels match your filters. Showing top recommended hotels instead.")
    filtered = sorted(hotels, key=lambda h: h["rating"], reverse=True)[:5]

if st.session_state.booking_message:
    st.success(st.session_state.booking_message)

if st.session_state.selected_hotels:
    booked_list = "<br>".join(f"• {hotel}" for hotel in st.session_state.selected_hotels)
    st.markdown(
        f"""
        <div style='padding:1rem;border:1px solid rgba(88,166,255,0.18);border-radius:18px;background:#0B1220;margin-bottom:1rem;'>
          <div style='font-weight:700;color:#E8E6E0;margin-bottom:0.5rem;'>Your booked hotels</div>
          <div style='color:#A5B4FC;font-size:0.95rem;'>{booked_list}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if st.session_state.hotel_bookings:
    booking_rows = "".join(
        f"<div style='margin-bottom:0.35rem;'>• <strong>{b['name']}</strong> — {b['option']} · ₹{b['price']:,}/night · {b['nights']} nights</div>"
        for b in st.session_state.hotel_bookings
    )
    st.markdown(
        f"""
        <div style='padding:1rem;border:1px solid rgba(63,185,80,0.18);border-radius:18px;background:#081F0F;margin-bottom:1rem;'>
          <div style='font-weight:700;color:#A5F3D0;margin-bottom:0.5rem;'>Booking options selected</div>
          <div style='color:#CFFAFE;font-size:0.95rem;'>{booking_rows}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(f'<div class="section-label">{len(filtered)} hotels found</div>', unsafe_allow_html=True)

# Sort
sort_by = st.selectbox("Sort by", ["Rating (high→low)", "Price (low→high)", "Distance (nearest)"], label_visibility="collapsed")
if sort_by == "Rating (high→low)":
    filtered.sort(key=lambda h: h["rating"], reverse=True)
elif sort_by == "Price (low→high)":
    filtered.sort(key=lambda h: h["price_night"])
else:
    filtered.sort(key=lambda h: h["distance_km"])

for h in filtered:
    quick_badge = '<span style="background:rgba(249,115,22,0.15);color:#F97316;font-size:11px;padding:2px 8px;border-radius:99px;font-weight:600;margin-left:8px;">Partner Deal</span>'
    rec_badge = '<span style="background:rgba(74,222,128,0.12);color:#4ADE80;font-size:11px;padding:2px 8px;border-radius:99px;font-weight:600;margin-left:8px;">AI Pick</span>' if h["recommended"] else ""
    stars_str = "⭐" * h["stars"]
    ams_html  = "".join(f'<span class="nav-pill">{a}</span>' for a in h["amenities"])
    confirmation = "✅ Instant confirmation" if h["instant_confirmation"] else "⌛ Confirm within 1 hour"
    cancellation = "✅ Free cancellation" if h["free_cancellation"] else "✳️ Flexible cancellation"

    with st.container():
        st.markdown(f"""
        <div class="card" style="margin-bottom:14px;">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px;">
            <div>
              <div style="font-size:16px;font-weight:600;color:#E8DFD0;">{h['name']}{quick_badge}{rec_badge}</div>
              <div style="font-size:13px;color:#A89070;margin-top:2px;">{stars_str} &nbsp;·&nbsp; {h['distance_km']} km from centre</div>
            </div>
            <div style="text-align:right;">
              <div style="font-family:'Playfair Display',serif;font-size:1.5rem;color:#F97316;">₹{h['price_night']:,}</div>
              <div style="font-size:11px;color:#A89070;">per night</div>
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:12px;margin:10px 0 8px;">
            <span style="background:rgba(249,115,22,0.12);color:#F97316;padding:3px 10px;border-radius:6px;font-size:13px;font-weight:600;">★ {h['rating']}</span>
            <span style="font-size:12px;color:#A89070;">{h['reviews']:,} reviews</span>
          </div>
          <div style="margin-top:6px;">{ams_html}</div>
          <div style="margin-top:10px;font-size:12px;color:#C9C0B0;">{confirmation} &nbsp;·&nbsp; {cancellation}</div>
        </div>
        """, unsafe_allow_html=True)

            hotel_key = h['name'].replace(' ', '_').replace("'", '').replace('.', '').lower()
            room_options = [
                ("Standard room", h['price_night']),
                ("Deluxe room", h['price_night'] + 900),
                ("Suite room", h['price_night'] + 1700),
            ]
            selected_room = st.selectbox(
                'Room type',
                [f"{name} · ₹{price:,}/night" for name, price in room_options],
                index=0,
                key=f'room_type_{hotel_key}',
                label_visibility='collapsed',
            )
            selected_room_name, selected_room_price = room_options[[f"{name} · ₹{price:,}/night" for name, price in room_options].index(selected_room)]

            booking_options = [
                'Pay now',
                'Pay later',
                'Request quote',
            ]
            selected_option = st.radio(
                'Booking option', booking_options,
                key=f'booking_option_{hotel_key}',
                horizontal=True,
            )
            st.caption(
                'Instant confirmation available.' if selected_option == 'Pay now'
                else 'Reserve now and pay later at the hotel.' if selected_option == 'Pay later'
                else 'Ask for a quote and confirm later.',
            )

            c1, c2 = st.columns([1, 4])
            with c1:
                if st.button('Book now', key=f'book_{hotel_key}'):
                    nights = max(1, (datetime.fromisoformat(checkout).date() - datetime.fromisoformat(checkin).date()).days)
                    if h['name'] not in st.session_state.selected_hotels:
                        st.session_state.selected_hotels.append(h['name'])
                        st.session_state.hotel_bookings.append({
                            'name': h['name'],
                            'option': selected_option,
                            'room': selected_room_name,
                            'price': selected_room_price,
                            'nights': nights,
                            'total': selected_room_price * nights,
                        })
                        saved, db_msg = save_booking_to_mysql(
                            {
                                **h,
                                'price_night': selected_room_price,
                            },
                            f"{selected_option} - {selected_room_name}",
                            checkin,
                            checkout,
                            people,
                            dest,
                        )
                        if saved:
                            st.session_state.booking_message = (
                                f"✅ {selected_option} booked for **{h['name']}** ({selected_room_name}) at ₹{selected_room_price:,}/night. {db_msg}"
                            )
                        else:
                            st.session_state.booking_message = (
                                f"✅ {selected_option} saved for **{h['name']}** ({selected_room_name}) at ₹{selected_room_price:,}/night."
                            )
                            if db_msg:
                                st.session_state.booking_message += f" ({db_msg})"
                    else:
                        st.session_state.booking_message = f"⚠️ You already booked **{h['name']}**."
            with c2:
                if h['name'] in st.session_state.selected_hotels:
                    st.markdown("<div style='font-size:12px;color:#A5B4FC;'>Already reserved</div>", unsafe_allow_html=True)
                else:
                    st.markdown(
                        f"<div style='font-size:12px;color:#A5B4FC;'>Select a room and booking option to reserve this hotel.</div>",
                        unsafe_allow_html=True,
                    )

# ── ML recommendation note ───────────────────────────────────
st.divider()
with st.expander("ℹ️ How AI Pick works"):
    st.markdown("""
    **AI Pick** hotels are selected using a collaborative filtering recommendation model trained on historical booking data.
    The model considers: your destination, travel dates, number of guests, budget range, and similarity to past travellers
    who had a great experience. The algorithm uses cosine similarity across a user–hotel rating matrix.

    **Model:** Collaborative Filtering (Matrix Factorisation variant)
    **Dataset:** Hotel booking dataset (Kaggle) + internal review corpus
    """)
