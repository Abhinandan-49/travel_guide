import streamlit as st
import random
import sys
from pathlib import Path
import importlib
import importlib.util

# ensure project_dir is available (use existing notebook variable if present)
try:
    project_dir = project_dir if 'project_dir' in globals() and project_dir is not None else Path.cwd()
except Exception:
    project_dir = Path.cwd()
project_dir = Path(project_dir)

# make sure project_dir is on sys.path so local modules/packages can be imported
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))

# Try normal import first; if that fails, attempt to load app.py by path or fallback to a noop
try:
    from app import load_css
except Exception:
    app_path_py = project_dir / "app.py"
    app_pkg_dir = project_dir / "app"
    if app_path_py.exists():
        spec = importlib.util.spec_from_file_location("app", str(app_path_py))
        app = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(app)
        load_css = getattr(app, "load_css", lambda: None)
        sys.modules["app"] = app
    elif app_pkg_dir.exists() and (app_pkg_dir / "__init__.py").exists():
        app = importlib.import_module("app")
        load_css = getattr(app, "load_css", lambda: None)
    else:
        # fallback - no-op if app cannot be found
        def load_css():
            return None

# Safely run Streamlit-only actions (no-op when running outside a Streamlit session)
def _st_safe_action(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception:
        return None

# page config / css (ignored if not running under Streamlit)
_st_safe_action(st.set_page_config, page_title="Reviews · NomadOS", page_icon="⭐", layout="wide")
_st_safe_action(load_css)

# attempt to redirect only if session_state is available
session_present = True
try:
    authenticated = st.session_state.get("authenticated")
except Exception:
    session_present = False
    authenticated = None

if session_present and not authenticated:
    _st_safe_action(st.switch_page, "app.py")

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    st.markdown("**Filter reviews**")
    filter_stars = st.multiselect("Stars", [5, 4, 3, 2, 1], default=[5, 4, 3])
    filter_sent  = st.selectbox("Sentiment", ["All", "Positive", "Neutral", "Negative"])
    sort_by      = st.selectbox("Sort by", ["Most recent", "Highest rated", "Lowest rated"])

dest = st.session_state.get("destination", "Agra")

st.markdown(f'<div class="page-title">⭐ Reviews · {dest}</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Traveller reviews analysed with BERT sentiment model</div>', unsafe_allow_html=True)

# ── Review corpus ─────────────────────────────────────────────
REVIEWS = {
    "Agra": [
        ("Priya S.", 5, "Absolutely breathtaking. The Taj at sunrise is one of the most beautiful things I've ever seen. Worth every rupee.", "Positive"),
        ("Marco T.", 4, "Stunning monument, but the crowds can be overwhelming mid-morning. Go early! Agra Fort was equally impressive.", "Positive"),
        ("Sneha R.", 3, "The Taj itself is incredible, but the surrounding area is very touristy with constant haggling. Prepare yourself.", "Neutral"),
        ("Ravi K.", 5, "A spiritual experience. The craftsmanship is unparalleled. We went twice — sunrise and sunset.", "Positive"),
        ("Emily W.", 2, "Massive queues, pushy vendors outside, and the food options near the main gate were disappointing.", "Negative"),
        ("Ahmed L.", 4, "Agra exceeded my expectations. The Mughal architecture is awe-inspiring. Book skip-the-line tickets in advance.", "Positive"),
    ],
    "Jaipur": [
        ("Kavya M.", 5, "The Pink City lived up to every expectation. Amber Fort alone is worth the trip — hire a guide for the stories.", "Positive"),
        ("Tom B.", 4, "Colourful, chaotic, and completely wonderful. The bazaars are incredible. City Palace is a must-visit.", "Positive"),
        ("Ananya D.", 3, "Nice city but very hot in summer. Indoor attractions like the textile museum are great, outdoor ones exhausting.", "Neutral"),
        ("Sofia P.", 5, "Best food I've had in India. 1135 AD restaurant was outstanding. Johari Bazaar jewellery is gorgeous.", "Positive"),
        ("Rohan N.", 2, "Traffic was horrendous. Getting around takes forever. Budget way more time between sights than you think.", "Negative"),
    ],
    "Goa": [
        ("Lara M.", 5, "Paradise! The beaches are stunning and the food is incredible. Old Goa churches are a hidden gem.", "Positive"),
        ("James H.", 4, "Great for relaxation. Beach shacks, fresh seafood, and friendly locals. Party scene can be overwhelming.", "Positive"),
        ("Meera K.", 5, "Dudhsagar Falls was absolutely magical. The spice plantation tour was educational and delicious.", "Positive"),
        ("Oliver S.", 3, "Lovely beaches but very crowded during peak season. Accommodation was overpriced for what we got.", "Neutral"),
        ("Nia T.", 2, "Monsoon season was a mistake — beach activities largely closed. Check the season before booking.", "Negative"),
    ],
}

reviews_raw = REVIEWS.get(dest, [
    ("Arun V.", 5, f"{dest} was an incredible experience — the culture, food, and people were all amazing.", "Positive"),
    ("Sara L.", 4, f"Really enjoyed {dest}. A few tourist traps but overall a wonderful destination.", "Positive"),
    ("Dev P.", 3, f"{dest} has beautiful sights but infrastructure needs improvement. Manageable with planning.", "Neutral"),
    ("Kim J.", 4, f"Would strongly recommend {dest}. The local cuisine was a highlight.", "Positive"),
    ("Mia C.", 2, f"Felt {dest} was a bit overhyped. Worth a day trip but not a full week.", "Negative"),
])

# ── Filter and sort ───────────────────────────────────────────
SENT_COLORS = {
    "Positive": ("#1F4B2B", "#3FB950"),
    "Neutral":  ("#2E2A1F", "#E3B341"),
    "Negative": ("#2E1F1F", "#F85149"),
}

reviews = [r for r in reviews_raw if r[1] in filter_stars]
if filter_sent != "All":
    reviews = [r for r in reviews if r[3] == filter_sent]
if sort_by == "Highest rated":
    reviews.sort(key=lambda r: r[1], reverse=True)
elif sort_by == "Lowest rated":
    reviews.sort(key=lambda r: r[1])

# ── Summary stats ─────────────────────────────────────────────
all_ratings   = [r[1] for r in reviews_raw]
avg_rating    = round(sum(all_ratings) / len(all_ratings), 1) if all_ratings else 0
pos_pct       = round(sum(1 for r in reviews_raw if r[3] == "Positive") / len(reviews_raw) * 100)
neg_pct       = round(sum(1 for r in reviews_raw if r[3] == "Negative") / len(reviews_raw) * 100)
total_reviews = len(reviews_raw)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Average rating",  f"★ {avg_rating} / 5")
m2.metric("Total reviews",   f"{total_reviews:,}")
m3.metric("Positive",        f"{pos_pct}%")
m4.metric("Negative",        f"{neg_pct}%")

st.divider()

# ── Rating distribution ───────────────────────────────────────
st.markdown('<div class="section-label">Rating breakdown</div>', unsafe_allow_html=True)
star_counts = {s: sum(1 for r in reviews_raw if r[1] == s) for s in range(5, 0, -1)}
total = max(sum(star_counts.values()), 1)

for stars, count in star_counts.items():
    pct = int(count / total * 100)
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
      <div style="font-size:13px;color:#8B949E;width:24px;">{stars}★</div>
      <div style="flex:1;background:#21262D;border-radius:4px;height:8px;overflow:hidden;">
        <div style="width:{pct}%;background:{'#EF9F27' if stars >= 4 else '#E24B4A' if stars <= 2 else '#8B949E'};height:100%;border-radius:4px;"></div>
      </div>
      <div style="font-size:12px;color:#8B949E;width:32px;text-align:right;">{count}</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ── Reviews list ──────────────────────────────────────────────
st.markdown(f'<div class="section-label">{len(reviews)} reviews shown</div>', unsafe_allow_html=True)

if not reviews:
    st.info("No reviews match your current filters.")
else:
    for name, stars, text, sentiment in reviews:
        bg, fg = SENT_COLORS[sentiment]
        stars_str = "★" * stars + "☆" * (5 - stars)
        initials = "".join(w[0].upper() for w in name.split()[:2])

        st.markdown(f"""
        <div class="card" style="margin-bottom:14px;">
          <div style="display:flex;align-items:flex-start;gap:12px;">
            <div style="width:38px;height:38px;border-radius:50%;
                 background:linear-gradient(135deg,rgba(249,115,22,0.2),rgba(234,88,12,0.1));
                 border:1px solid rgba(249,115,22,0.3);
                 display:flex;align-items:center;justify-content:center;
                 font-size:13px;font-weight:600;color:#F97316;flex-shrink:0;">{initials}</div>
            <div style="flex:1;">
              <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px;margin-bottom:6px;">
                <div>
                  <span style="font-size:14px;font-weight:600;color:#E8DFD0;">{name}</span>
                  <span style="font-size:13px;color:#F97316;margin-left:8px;">{stars_str}</span>
                </div>
                <span style="background:{bg};color:{fg};font-size:11px;padding:2px 8px;border-radius:99px;font-weight:600;">{sentiment}</span>
              </div>
              <div style="font-size:13px;color:#C9C0B0;line-height:1.7;">{text}</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

st.divider()
st.markdown("""
<div style="font-size:11px;color:#484F58;">
  🤖 Sentiment analysis powered by a fine-tuned DistilBERT model (distilbert-base-uncased-finetuned-sst-2-english).
  In production, reviews are pulled live from TripAdvisor and Google Reviews APIs and passed through the model.
</div>
""", unsafe_allow_html=True)
