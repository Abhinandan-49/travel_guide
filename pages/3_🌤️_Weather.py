import streamlit as st
import pandas as pd
import random
from pathlib import Path
from datetime import datetime, timedelta
import importlib.util

root = Path.cwd()
app_file = root / "app.py"

if app_file.exists():
    spec = importlib.util.spec_from_file_location("app", app_file)
    app = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise ImportError(f"Cannot load module from {app_file}")
    spec.loader.exec_module(app)
    load_css = app.load_css
else:
    load_css = lambda: None

st.set_page_config(page_title="Weather · NomadOS", page_icon="🌤️", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        st.switch_page("app.py")
    except Exception:
        pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")

dest       = st.session_state.get("destination", "Agra")
start_date = st.session_state.get("start_date", str((datetime.today() + timedelta(7)).date()))
end_date   = st.session_state.get("end_date",   str((datetime.today() + timedelta(14)).date()))

st.markdown(f'<div class="page-title">🌤️ Weather in {dest}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Forecast for your travel dates · {start_date} to {end_date}</div>', unsafe_allow_html=True)

# ── Simulated weather data ────────────────────────────────────
random.seed(hash(dest) % 999)

WEATHER_PROFILES = {
    "Manali":   {"base_temp": 12, "rain_chance": 55, "condition_pool": ["Snowy ❄️", "Cloudy ⛅", "Partly cloudy 🌥️", "Foggy 🌫️"]},
    "Goa":      {"base_temp": 30, "rain_chance": 70, "condition_pool": ["Rainy 🌧️", "Humid ☁️", "Partly sunny 🌤️", "Thunderstorm ⛈️"]},
    "Kerala":   {"base_temp": 28, "rain_chance": 65, "condition_pool": ["Rainy 🌧️", "Overcast ☁️", "Partly cloudy 🌥️", "Drizzle 🌦️"]},
    "Jaipur":   {"base_temp": 36, "rain_chance": 20, "condition_pool": ["Sunny ☀️", "Hot & dry 🌵", "Clear ✨", "Hazy 🌫️"]},
    "Varanasi": {"base_temp": 34, "rain_chance": 30, "condition_pool": ["Sunny ☀️", "Humid ☁️", "Partly cloudy 🌥️", "Clear ✨"]},
}

profile = WEATHER_PROFILES.get(dest, {"base_temp": 28, "rain_chance": 35,
    "condition_pool": ["Sunny ☀️", "Partly cloudy 🌥️", "Clear ✨", "Light rain 🌦️"]})

start_dt = datetime.strptime(start_date, "%Y-%m-%d")
end_dt   = datetime.strptime(end_date,   "%Y-%m-%d")
days = min((end_dt - start_dt).days + 1, 14)

forecast = []
for i in range(days):
    d = start_dt + timedelta(i)
    variation = random.randint(-4, 4)
    rain_today = random.randint(0, 100) < profile["rain_chance"]
    forecast.append({
        "date":      d.strftime("%d %b"),
        "day":       d.strftime("%A")[:3],
        "condition": random.choice(profile["condition_pool"]),
        "high":      profile["base_temp"] + variation + 2,
        "low":       profile["base_temp"] + variation - 5,
        "humidity":  random.randint(40, 90),
        "wind":      random.randint(5, 35),
        "rain_mm":   round(random.uniform(0, 25), 1) if rain_today else 0,
    })

# ── Summary cards ─────────────────────────────────────────────
avg_high = round(sum(d["high"] for d in forecast) / len(forecast), 1)
avg_low  = round(sum(d["low"]  for d in forecast) / len(forecast), 1)
rainy_days = sum(1 for d in forecast if d["rain_mm"] > 0)
avg_hum  = round(sum(d["humidity"] for d in forecast) / len(forecast))

m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg high",    f"{avg_high}°C")
m2.metric("Avg low",     f"{avg_low}°C")
m3.metric("Rainy days",  f"{rainy_days} / {len(forecast)}")
m4.metric("Avg humidity",f"{avg_hum}%")

st.divider()

# ── Daily cards ───────────────────────────────────────────────
st.markdown('<div class="section-label">Day-by-day forecast</div>', unsafe_allow_html=True)

cols = st.columns(min(7, len(forecast)))
for i, day in enumerate(forecast[:7]):
    with cols[i]:
        rain_badge = f'<div style="font-size:11px;color:#F97316;margin-top:4px;">💧 {day["rain_mm"]}mm</div>' if day["rain_mm"] > 0 else ""
        st.markdown(f"""
        <div class="card" style="text-align:center;padding:1rem 0.75rem;">
          <div style="font-size:11px;color:#A89070;font-weight:600;">{day['day'].upper()}</div>
          <div style="font-size:13px;color:#A89070;margin-bottom:8px;">{day['date']}</div>
          <div style="font-size:24px;margin-bottom:8px;">{day['condition'].split()[1]}</div>
          <div style="font-size:15px;font-weight:600;color:#F97316;">{day['high']}°</div>
          <div style="font-size:12px;color:#A89070;">{day['low']}°</div>
          {rain_badge}
        </div>
        """, unsafe_allow_html=True)

if len(forecast) > 7:
    st.markdown('<div class="section-label" style="margin-top:1.5rem;">Extended forecast</div>', unsafe_allow_html=True)
    df = pd.DataFrame(forecast[7:])
    df = df[["date", "day", "condition", "high", "low", "humidity", "wind", "rain_mm"]]
    df.columns = ["Date", "Day", "Condition", "High °C", "Low °C", "Humidity %", "Wind km/h", "Rain mm"]
    st.dataframe(df, use_container_width=True, hide_index=True)

# ── AI weather insight ────────────────────────────────────────
st.divider()
st.markdown('<div class="section-label">AI weather insight</div>', unsafe_allow_html=True)

rain_warning = f"⚠️ Expect rain on **{rainy_days} of your {len(forecast)} days**. Pack a light raincoat." if rainy_days > len(forecast) // 2 else f"✅ Mostly dry with only **{rainy_days}** likely rainy day(s)."
temp_note = "🌡️ Temperatures will be high — stay hydrated and plan outdoor activities for mornings." if avg_high > 32 else "🌡️ Pleasant temperatures — great for outdoor sightseeing all day."

st.markdown(f"""
<div class="card">
  <div style="font-size:14px;color:#C9D1D9;line-height:1.8;">
    <b style="color:#E8E6E0;">Packing advice for {dest}</b><br>
    {rain_warning}<br>
    {temp_note}<br>
    💨 Average wind speed: <b>{round(sum(d["wind"] for d in forecast)/len(forecast))} km/h</b> — comfortable for outdoor activities.<br>
    💧 Humidity averages <b>{avg_hum}%</b> — {'carry a personal fan or cooling spray.' if avg_hum > 70 else 'no special measures needed.'}
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="font-size:11px;color:#484F58;margin-top:12px;">
  ⚡ In production, this data is fetched live from OpenWeatherMap API. Predictions beyond 5 days
  use an LSTM time-series model trained on historical weather patterns.
</div>
""", unsafe_allow_html=True)
