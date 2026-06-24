import streamlit as st
import sys
from pathlib import Path

proj_root = (Path(__file__).parent.parent if "__file__" in globals() else Path.cwd())
sys.path.append(str(proj_root))
try:
    from app import load_css
except Exception:
    load_css = lambda: None

st.set_page_config(page_title="Currency · NomadOS", page_icon="💱", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        st.switch_page("app.py")
    except Exception:
        pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    st.markdown("""<div style="font-size:12px;color:#A89070;line-height:1.6;">
    Exchange rates are indicative reference rates. Always check your bank or exchange 
    bureau for live rates before transacting.
    </div>""", unsafe_allow_html=True)

st.markdown('<div class="page-title">💱 Currency Converter</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Convert Indian Rupees to major travel currencies · Reference rates</div>', unsafe_allow_html=True)

# ── Currency data ─────────────────────────────────────────────
CURRENCIES = {
    "🇺🇸 USD · US Dollar":        {"code": "USD", "rate": 0.01200, "symbol": "$"},
    "🇪🇺 EUR · Euro":              {"code": "EUR", "rate": 0.01105, "symbol": "€"},
    "🇬🇧 GBP · British Pound":    {"code": "GBP", "rate": 0.00945, "symbol": "£"},
    "🇦🇪 AED · UAE Dirham":       {"code": "AED", "rate": 0.04407, "symbol": "د.إ"},
    "🇸🇬 SGD · Singapore Dollar": {"code": "SGD", "rate": 0.01607, "symbol": "S$"},
    "🇹🇭 THB · Thai Baht":        {"code": "THB", "rate": 0.40900, "symbol": "฿"},
    "🇯🇵 JPY · Japanese Yen":     {"code": "JPY", "rate": 1.86700, "symbol": "¥"},
    "🇦🇺 AUD · Australian Dollar":{"code": "AUD", "rate": 0.01860, "symbol": "A$"},
    "🇨🇦 CAD · Canadian Dollar":  {"code": "CAD", "rate": 0.01651, "symbol": "CA$"},
    "🇲🇾 MYR · Malaysian Ringgit":{"code": "MYR", "rate": 0.05450, "symbol": "RM"},
}

# ── Converter ─────────────────────────────────────────────────
st.markdown('<div class="section-label">Convert</div>', unsafe_allow_html=True)

c1, c2 = st.columns([2, 3])
with c1:
    inr_amount = st.number_input(
        "Amount in ₹ INR",
        min_value=1,
        max_value=10_000_000,
        value=10000,
        step=100,
        help="Enter the rupee amount you want to convert"
    )
with c2:
    selected_currency = st.selectbox("Convert to", list(CURRENCIES.keys()))

cur = CURRENCIES[selected_currency]
converted = inr_amount * cur["rate"]

st.markdown(f"""
<div class="card" style="margin:1rem 0;border-color:rgba(249,115,22,0.35);
     background:rgba(249,115,22,0.04);">
  <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem;">
    <div>
      <div style="font-size:12px;color:#A89070;text-transform:uppercase;
           letter-spacing:0.07em;font-weight:600;">You have</div>
      <div style="font-family:'Playfair Display',serif;font-size:2.5rem;
           color:#E8DFD0;margin-top:4px;">₹{inr_amount:,.0f}</div>
      <div style="font-size:12px;color:#A89070;margin-top:4px;">Indian Rupee</div>
    </div>
    <div style="font-size:2rem;color:#F97316;">⇄</div>
    <div style="text-align:right;">
      <div style="font-size:12px;color:#A89070;text-transform:uppercase;
           letter-spacing:0.07em;font-weight:600;">You get</div>
      <div style="font-family:'Playfair Display',serif;font-size:2.5rem;
           color:#F97316;margin-top:4px;">{cur['symbol']}{converted:,.2f}</div>
      <div style="font-size:12px;color:#A89070;margin-top:4px;">{cur['code']}</div>
    </div>
  </div>
  <div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #3D2E1A;
       font-size:12px;color:#5C4A32;">
    Rate: 1 ₹ = {cur['symbol']}{cur['rate']:.5f} · 
    1 {cur['code']} = ₹{1/cur['rate']:.2f}
  </div>
</div>
""", unsafe_allow_html=True)

# ── Quick convert grid ────────────────────────────────────────
st.divider()
st.markdown('<div class="section-label">Quick convert — all currencies</div>', unsafe_allow_html=True)

quick_amounts = [500, 1000, 5000, 10000, 50000]
selected_quick = st.radio(
    "Quick amount",
    quick_amounts,
    format_func=lambda x: f"₹{x:,}",
    horizontal=True,
    label_visibility="collapsed"
)

cols = st.columns(2)
for i, (name, cur) in enumerate(CURRENCIES.items()):
    with cols[i % 2]:
        result = selected_quick * cur["rate"]
        flag_and_code = name.split("·")[0].strip()
        full_name = name.split("·")[1].strip()
        st.markdown(f"""
        <div class="card" style="margin-bottom:10px;display:flex;
             align-items:center;justify-content:space-between;">
          <div>
            <div style="font-size:14px;font-weight:600;color:#E8DFD0;">{flag_and_code}</div>
            <div style="font-size:12px;color:#A89070;margin-top:2px;">{full_name}</div>
          </div>
          <div style="text-align:right;">
            <div style="font-family:'Playfair Display',serif;font-size:1.3rem;color:#F97316;">
              {cur['symbol']}{result:,.2f}
            </div>
            <div style="font-size:11px;color:#5C4A32;">for ₹{selected_quick:,}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("""
<div style="font-size:11px;color:#5C4A32;margin-top:1rem;text-align:center;">
  ⚡ Indicative rates · For accurate rates use your bank or RBI reference rate
</div>
""", unsafe_allow_html=True)
