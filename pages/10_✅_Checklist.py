import streamlit as st
import sys
from pathlib import Path

proj_root = (Path(__file__).parent.parent if "__file__" in globals() else Path.cwd())
sys.path.append(str(proj_root))
try:
    from app import load_css
except Exception:
    load_css = lambda: None

st.set_page_config(page_title="Checklist · NomadOS", page_icon="✅", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        st.switch_page("app.py")
    except Exception:
        pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    if st.button("🔄 Reset checklist", use_container_width=True):
        for key in list(st.session_state.keys()):
            if key.startswith("chk_"):
                del st.session_state[key]
        st.session_state.custom_items = []
        st.rerun()

dest = st.session_state.get("destination", "your destination")

st.markdown(f'<div class="page-title">✅ Travel Checklist</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Smart packing guide for {dest} · Check off as you pack</div>', unsafe_allow_html=True)

# ── Destination-aware base items ──────────────────────────────
BASE_CHECKLIST = {
    "📄 Documents": [
        "Passport / Aadhar Card",
        "Printed hotel bookings",
        "Travel insurance policy",
        "Flight / train tickets",
        "Emergency contact card",
        "Photo ID (driver's licence / Voter ID)",
    ],
    "👗 Clothing": [
        "Comfortable walking shoes",
        "Formal outfit (1–2)",
        "Casual clothes (per day)",
        "Undergarments & socks",
        "Sleepwear",
        "Light jacket / sweater",
        "Rain poncho / umbrella",
    ],
    "🔌 Electronics": [
        "Phone charger",
        "Power bank (10,000+ mAh)",
        "Universal travel adapter",
        "Earphones / headphones",
        "Camera + memory cards",
        "Laptop + charger (if needed)",
    ],
    "💊 Health & Hygiene": [
        "Prescription medicines",
        "First aid kit (bandages, antiseptic)",
        "Paracetamol / Ibuprofen",
        "Sunscreen SPF 50+",
        "Insect repellent",
        "Hand sanitiser",
        "Face masks",
        "Toothbrush & toothpaste",
    ],
    "🧴 Toiletries": [
        "Shampoo & conditioner",
        "Soap / body wash",
        "Deodorant",
        "Moisturiser",
        "Lip balm",
    ],
    "🎒 Misc Essentials": [
        "Small day backpack",
        "Reusable water bottle",
        "Snacks for journey",
        "Cash (small denominations)",
        "UPI / digital wallet set up",
        "Notebook & pen",
        "Earplugs (for flights / trains)",
    ],
}

# ── Destination-specific extras ───────────────────────────────
DEST_EXTRAS = {
    "Goa":      {"🏖️ Beach Essentials": ["Swimwear / bikini", "Beach towel", "Flip flops", "Waterproof phone pouch", "Snorkelling gear"]},
    "Manali":   {"🏔️ Mountain Gear":    ["Thermal innerwear", "Heavy woollen jacket", "Snow boots / trekking shoes", "Balaclava & gloves", "Altitude sickness tablets"]},
    "Kerala":   {"🌿 Kerala Essentials": ["Lightweight cotton clothes", "Mosquito repellent cream", "Waterproof bag for backwaters", "Casual salwar / lungi"]},
    "Rishikesh":{"🧗 Adventure Gear":   ["Quick-dry clothes", "Trekking poles", "Waterproof jacket", "Sturdy sandals for rafting"]},
    "Varanasi": {"🛕 Temple Essentials": ["Conservative clothing (shoulders + knees covered)", "Cloth bag (no plastic near ghats)", "Comfortable walking sandals"]},
    "Jaipur":   {"🌵 Rajasthan Pack":   ["Lightweight cotton fabrics", "Wide-brim sun hat", "Electrolyte sachets", "Sunglasses UV400"]},
}

dest_extras = DEST_EXTRAS.get(dest, {})
all_categories = {**BASE_CHECKLIST, **dest_extras}

# ── Session state initialisation ──────────────────────────────
if "custom_items" not in st.session_state:
    st.session_state.custom_items = []

# Pre-initialise checkboxes to False if not set
for cat, items in all_categories.items():
    for item in items:
        key = f"chk_{cat}_{item}"
        if key not in st.session_state:
            st.session_state[key] = False

# ── Progress bar ──────────────────────────────────────────────
total_items = sum(len(v) for v in all_categories.values()) + len(st.session_state.custom_items)
checked_items = sum(
    1 for cat, items in all_categories.items()
    for item in items
    if st.session_state.get(f"chk_{cat}_{item}", False)
) + sum(
    1 for item in st.session_state.custom_items
    if st.session_state.get(f"chk_custom_{item}", False)
)

pct = int(checked_items / total_items * 100) if total_items > 0 else 0
pct_color = "#4ADE80" if pct == 100 else "#F97316" if pct > 50 else "#FBBF24"

st.markdown(f"""
<div class="card" style="margin-bottom:1.5rem;">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
    <div style="font-size:14px;font-weight:600;color:#E8DFD0;">Packing progress</div>
    <div style="font-family:'Playfair Display',serif;font-size:1.4rem;color:{pct_color};">{pct}%</div>
  </div>
  <div style="background:#2A1F0F;border-radius:99px;height:10px;overflow:hidden;">
    <div style="width:{pct}%;background:linear-gradient(90deg,#F97316,#FBBF24);
         height:100%;border-radius:99px;transition:width 0.4s ease;"></div>
  </div>
  <div style="font-size:12px;color:#A89070;margin-top:8px;">
    {checked_items} of {total_items} items packed
    {"· 🎉 All set to go!" if pct == 100 else ""}
  </div>
</div>
""", unsafe_allow_html=True)

# ── Checklist categories ──────────────────────────────────────
for cat, items in all_categories.items():
    cat_checked = sum(1 for item in items if st.session_state.get(f"chk_{cat}_{item}", False))
    badge_color = "#4ADE80" if cat_checked == len(items) else "#F97316"

    with st.expander(f"{cat}  ·  {cat_checked}/{len(items)}", expanded=True):
        for item in items:
            key = f"chk_{cat}_{item}"
            checked = st.checkbox(item, key=key)
            if checked:
                st.markdown(f"""
                <div style="font-size:12px;color:#5C4A32;margin-top:-18px;
                     padding-left:28px;margin-bottom:4px;">✓ Packed</div>
                """, unsafe_allow_html=True)

# ── Custom items ──────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-label">Add custom items</div>', unsafe_allow_html=True)

c1, c2 = st.columns([4, 1])
with c1:
    new_item = st.text_input("Item name", placeholder="e.g. Yoga mat, extra lens, guidebook…", label_visibility="collapsed")
with c2:
    if st.button("Add item", use_container_width=True):
        if new_item.strip() and new_item.strip() not in st.session_state.custom_items:
            st.session_state.custom_items.append(new_item.strip())
            st.rerun()

if st.session_state.custom_items:
    st.markdown('<div class="section-label">Your custom items</div>', unsafe_allow_html=True)
    for item in st.session_state.custom_items:
        key = f"chk_custom_{item}"
        st.checkbox(item, key=key)

# ── Download checklist ────────────────────────────────────────
st.divider()
lines = [f"NomadOS Travel Checklist — {dest}", "=" * 50, ""]
for cat, items in all_categories.items():
    lines.append(f"\n{cat}")
    for item in items:
        tick = "✓" if st.session_state.get(f"chk_{cat}_{item}", False) else "○"
        lines.append(f"  {tick}  {item}")
if st.session_state.custom_items:
    lines.append("\n🎒 Custom Items")
    for item in st.session_state.custom_items:
        tick = "✓" if st.session_state.get(f"chk_custom_{item}", False) else "○"
        lines.append(f"  {tick}  {item}")

content = "\n".join(lines)
st.download_button(
    "📥 Download checklist as TXT",
    data=content,
    file_name=f"nomados_checklist_{dest.lower().replace(' ','_')}.txt",
    mime="text/plain",
    use_container_width=True,
)
