import os
import streamlit as st
import random
import sys
from pathlib import Path

# Jupyter notebooks don't define __file__; fall back to notebook cwd
try:
    _base = Path(__file__).parent.parent
except NameError:
    _base = Path.cwd()
sys.path.append(str(_base))
from app import load_css

try:
    import openai
except ImportError:
    openai = None

OPENAI_KEY = None
try:
    OPENAI_KEY = st.secrets.get("OPENAI_KEY") or st.secrets.get("OPENAI_API_KEY")
except Exception:
    OPENAI_KEY = None
OPENAI_KEY = OPENAI_KEY or os.getenv("OPENAI_KEY") or os.getenv("OPENAI_API_KEY")
if openai is not None and OPENAI_KEY:
    openai.api_key = OPENAI_KEY

st.set_page_config(page_title="AI Assistant · NomadOS", page_icon="🤖", layout="wide")
load_css()

if not st.session_state.get("authenticated"):
    try:
        _st_safe_action(st.switch_page, "app.py")
    except NameError:
        try:
            st.switch_page("app.py")
        except Exception:
            pass

with st.sidebar:
    st.page_link("pages/1_🗺️_Dashboard.py", label="← Back to dashboard")
    st.divider()
    st.markdown("**Assistant mode**")
    mode = st.selectbox("Mode", ["General travel guide", "Budget planner", "Food & dining", "Safety & emergency"])
    lang = st.selectbox("Language", ["English", "Hindi", "Tamil", "Bengali", "Marathi"])
    st.divider()
    if st.button("Clear chat"):
        st.session_state.chat_messages = []
        st.rerun()

dest   = st.session_state.get("destination", "Agra")
days   = st.session_state.get("num_days", 7)
budget = st.session_state.get("budget", "Mid-range (₹10k–30k)")

st.markdown(f'<div class="page-title">🤖 AI Travel Assistant</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Your smart guide for {dest} · {mode} mode</div>', unsafe_allow_html=True)

# ── Simulated AI responses ────────────────────────────────────
RESPONSES = {
    "Agra": {
        "taj": "The Taj Mahal is best visited at **sunrise (6–8 AM)** — the crowds are thin and the light is golden. Book tickets online at asi.nic.in to skip the queues. Entry is ₹1100 for foreigners and ₹50 for Indian nationals.",
        "food": "In Agra, try: **Pinch of Spice** for fine Mughlai, **Dasaprakash** for South Indian, and the iconic **petha** sweet from Panchi Petha. Street food around Sadar Bazaar is excellent — try bedai with aloo sabzi for breakfast.",
        "hotel": "For budget stays, look near the Taj Ganj area. Mid-range: The Coral Tree, Radisson Blu Agra. Luxury: Oberoi Amarvilas (Taj-facing rooms are magical but expensive — ₹40,000+/night).",
        "transport": "Auto-rickshaws are the easiest way to get around. Negotiate before boarding — typical fare ₹30–100 for short hops. Ola/Uber also operate here. For day trips to Fatehpur Sikri, hire a private car (₹1,500–2,000).",
    },
    "Jaipur": {
        "fort": "Amber Fort is the highlight of Jaipur. Take the Jeep ride up (₹150/person) rather than walking. Hire a guide (₹300–500) — the mirror work in Sheesh Mahal is explained beautifully. Go before 10 AM.",
        "food": "Jaipur's food scene is superb. Must-try: **Dal Baati Churma** at Chokhi Dhani, **Laal Maas** (fiery mutton curry) at Suvarna Mahal, and street chaat at Masala Chowk near Ram Niwas Garden.",
        "shopping": "Johari Bazaar for jewellery and gems. Bapu Bazaar for juttis (leather shoes) and textiles. Anokhi Museum shop for authentic block-print fabrics. Always bargain — start at 40–50% of asking price.",
    },
}

GENERIC_RESPONSES = [
    f"For {dest}, the best time to visit outdoor attractions is early morning (7–10 AM) before the heat peaks. Carry water and wear light, breathable clothing.",
    f"Getting around {dest}: Auto-rickshaws are cheapest, Ola/Uber more reliable. Negotiate auto fares before boarding. For longer distances, local buses are very affordable.",
    f"Budgeting for {dest} on {budget}: Accommodation takes roughly 40% of your budget, food 20–25%, transport 15%, and activities 15–20%.",
    f"Safety in {dest}: Keep a photocopy of your ID. Use reputed tour operators. Avoid carrying large amounts of cash. Tourist helpline: 1363.",
    f"Must-try local dishes in {dest}: Ask locals for their recommendations — they always know the hidden gems that don't appear on tourist menus.",
]

def get_ai_response(message, dest):
    if openai is not None and OPENAI_KEY:
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"You are a smart travel assistant for {dest}, India. Give concise, practical advice."},
                    {"role": "user",   "content": message}
                ],
                max_tokens=300,
                temperature=0.6,
            )

            choice = response.choices[0]
            if hasattr(choice, "message"):
                return choice.message["content"].strip()
            return getattr(choice, "text", str(choice)).strip()
        except Exception as exc:
            return f"OpenAI request failed: {exc}"

    msg_lower = message.lower()
    dest_resp = RESPONSES.get(dest, {})

    for keyword, response in dest_resp.items():
        if keyword in msg_lower:
            return response

    # Try generic keywords
    if any(w in msg_lower for w in ["food", "eat", "restaurant", "cuisine", "drink"]):
        return f"**Food in {dest}**: The local cuisine is a highlight! Look for dhabas (local restaurants) for authentic flavours. Avoid roadside water — stick to sealed bottles. Ask your hotel for their top picks — staff recommendations are gold."
    if any(w in msg_lower for w in ["hotel", "stay", "accommodation", "hostel"]):
        return f"**Accommodation in {dest}**: For {budget}, I'd recommend booking 3–4 months in advance for peak season. Platforms like MakeMyTrip and Booking.com often have India-specific deals. Consider homestays for a more authentic experience."
    if any(w in msg_lower for w in ["transport", "travel", "get around", "taxi", "auto", "bus"]):
        return f"**Getting around {dest}**: Ola and Uber are the safest bets for first-timers. Auto-rickshaws are cheaper but negotiate the fare upfront. For day trips, hire a driver for the day (₹1,500–2,500) — much easier than figuring out buses."
    if any(w in msg_lower for w in ["safe", "safety", "emergency", "police", "medical"]):
        return "**Emergency numbers**: Police: 112 | Ambulance: 108 | Tourist Helpline: 1363 | Fire: 101. Keep your hotel's number saved. India is generally safe for tourists — basic precautions apply as in any city."
    if any(w in msg_lower for w in ["weather", "rain", "temperature", "climate", "season"]):
        return f"**Weather advice for {dest}**: Check the Weather tab for your specific travel dates. As a rule: October–March is the best season for most Indian destinations. Summers (April–June) are hot. Monsoon (July–September) can be beautiful but disruptive."
    if any(w in msg_lower for w in ["budget", "cost", "price", "money", "rupee", "cheap"]):
        return f"**Budget tips for {dest}**: Eat where locals eat — a full meal at a dhaba costs ₹80–150. Use public transport where possible. Visit attractions on weekdays. Many museums are free or discounted on the first Sunday of the month."

    return random.choice(GENERIC_RESPONSES)

# ── Initialise chat ───────────────────────────────────────────
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": f"Namaste! 🙏 I'm your AI travel assistant for **{dest}**. I can help with hotels, food, transport, sightseeing, budget tips, and safety. What would you like to know?"
        }
    ]

# ── Render chat history ───────────────────────────────────────
for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else "🧑"):
        st.markdown(msg["content"])

# ── Quick prompt buttons ──────────────────────────────────────
st.markdown('<div class="section-label" style="margin-top:1rem;">Quick questions</div>', unsafe_allow_html=True)
quick_prompts = [
    f"Best food in {dest}",
    f"How to get around {dest}",
    f"Top hotels for {budget}",
    "Safety tips",
    "Best time to visit",
    "Budget breakdown",
]

cols = st.columns(3)
for i, prompt in enumerate(quick_prompts):
    with cols[i % 3]:
        if st.button(prompt, key=f"quick_{i}", use_container_width=True):
            st.session_state.chat_messages.append({"role": "user", "content": prompt})
            response = get_ai_response(prompt, dest)
            st.session_state.chat_messages.append({"role": "assistant", "content": response})
            st.rerun()

# ── Chat input ────────────────────────────────────────────────
if user_input := st.chat_input(f"Ask anything about {dest}…"):
    st.session_state.chat_messages.append({"role": "user", "content": user_input})

    with st.spinner("Thinking…"):
        import time; time.sleep(0.5)
        response = get_ai_response(user_input, dest)

    st.session_state.chat_messages.append({"role": "assistant", "content": response})
    st.rerun()

# ── API connection note ───────────────────────────────────────
with st.expander("ℹ️ Connect to real LLM API"):
    st.markdown("""
    Replace the `get_ai_response()` function with a real OpenAI / Gemini API call:

    ```python
    import openai
    openai.api_key = "YOUR_KEY"

    def get_ai_response(message, dest):
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a smart travel assistant for {dest}, India. Give concise, practical advice."},
                {"role": "user",   "content": message}
            ]
        )
        return response.choices[0].message.content
    ```

    Store your API key in Streamlit secrets (`st.secrets["OPENAI_KEY"]`) or set the environment variable `OPENAI_KEY`.
    """)
