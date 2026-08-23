import json
import base64
import math
import os
import re
from pathlib import Path

import requests
import streamlit as st
import folium
from streamlit_folium import st_folium

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="MP YatraAI",
    page_icon="🌄",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"
ASSETS_DIR = BASE_DIR / "assets"
TOURIST_FILE = DATA_DIR / "tourist_places.json"
ROUTES_FILE = DATA_DIR / "routes.json"
BACKGROUND_FILE = ASSETS_DIR / "mp_heritage.jpg"


# =========================================================
# LOAD BACKGROUND IMAGE
# =========================================================

def load_background_base64(file_path):
    if not file_path.exists():
        return ""
    try:
        return base64.b64encode(file_path.read_bytes()).decode("utf-8")
    except Exception:
        return ""


background_base64 = load_background_base64(BACKGROUND_FILE)

if background_base64:
    background_css = (
        "background-image: linear-gradient(rgba(0,0,0,0.45), rgba(0,0,0,0.55)), "
        f'url("data:image/jpeg;base64,{background_base64}");'
    )
else:
    background_css = "background-image: linear-gradient(135deg, #12343b, #6b3f20);"


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    f"""
<style>
#MainMenu {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
header {{ background: transparent; }}

.stApp {{
    {background_css}
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    min-height: 100vh;
}}

.block-container {{
    max-width: 1250px;
    padding-top: 30px;
    padding-bottom: 50px;
}}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, rgba(5,20,30,0.98), rgba(10,35,40,0.96));
}}
[data-testid="stSidebar"] * {{
    color: white;
}}

.hero-title {{
    text-align: center;
    font-size: 58px;
    font-weight: 900;
    color: white;
    text-shadow: 2px 3px 12px rgba(0,0,0,0.9);
    margin-bottom: 5px;
}}
.hero-subtitle {{
    text-align: center;
    color: #f5d98b;
    font-size: 27px;
    font-weight: 700;
    font-style: italic;
    text-shadow: 2px 2px 8px rgba(0,0,0,0.9);
}}
.hero-description {{
    text-align: center;
    color: white;
    font-size: 17px;
    margin-top: 12px;
    margin-bottom: 35px;
    text-shadow: 2px 2px 8px rgba(0,0,0,0.9);
}}

.section-title {{
    color: white;
    font-size: 30px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 18px;
    text-shadow: 2px 2px 8px rgba(0,0,0,0.8);
}}

.travel-card {{
    background: rgba(255,255,255,0.95);
    border-radius: 18px;
    padding: 20px;
    min-height: 145px;
    margin-bottom: 18px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.25);
}}
.travel-card-title {{
    color: #182233;
    font-size: 20px;
    font-weight: 800;
    margin-bottom: 8px;
}}
.travel-card-text {{
    color: #526173;
    font-size: 15px;
    line-height: 1.6;
}}

.destination-card {{
    background: rgba(255,255,255,0.96);
    border-radius: 15px;
    padding: 14px;
    margin-bottom: 12px;
    min-height: 100px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.2);
}}
.destination-title {{
    color: #075985;
    font-weight: 800;
    font-size: 17px;
}}
.destination-city {{
    color: #64748b;
    font-size: 14px;
    margin-top: 5px;
}}
.destination-category {{
    display: inline-block;
    margin-top: 7px;
    padding: 4px 9px;
    border-radius: 10px;
    background: #dff4e8;
    color: #087443;
    font-size: 12px;
    font-weight: 700;
}}

.ai-card {{
    background: linear-gradient(135deg, rgba(40,30,100,0.97), rgba(115,40,220,0.96));
    border-radius: 22px;
    padding: 28px;
    margin-top: 25px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.35);
}}
.ai-title {{
    color: white;
    font-size: 28px;
    font-weight: 800;
}}
.ai-text {{
    color: white;
    font-size: 16px;
    margin-top: 8px;
}}

.stButton > button {{
    width: 100%;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 700;
}}

[data-testid="stMetric"] {{
    background: rgba(255,255,255,0.94);
    padding: 15px;
    border-radius: 14px;
    box-shadow: 0 5px 15px rgba(0,0,0,0.18);
}}

div[data-baseweb="select"] > div {{
    border-radius: 10px;
}}

/* =========================================================
   GLOBAL TEXT VISIBILITY FIX
   Streamlit's default text is dark and becomes unreadable
   against the dark background image. Force it white with
   a shadow everywhere it isn't already covered by a custom
   card class.
========================================================= */

h1, h2, h3, h4, h5, h6,
.stMarkdown p,
.stMarkdown li,
.stMarkdown span,
label,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] {{
    color: white !important;
    text-shadow: 1px 1px 6px rgba(0,0,0,0.85);
}}

/* Metric numbers/labels sit inside a white card already,
   so force them back to dark text for contrast there */
[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricLabel"] {{
    color: #182233 !important;
    text-shadow: none !important;
}}

/* Success / warning / error / info boxes: keep readable
   dark text on their own colored backgrounds */
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {{
    color: #182233 !important;
    text-shadow: none !important;
}}

/* Selectbox current value + options: dark text, they sit
   on a white box */
div[data-baseweb="select"] * {{
    color: #182233 !important;
    text-shadow: none !important;
}}

/* Caption under the route map / footer captions */
.stCaption, [data-testid="stCaptionContainer"] p {{
    color: #f1f1f1 !important;
}}

/* =========================================================
   ALERT BOXES (success / warning / error / info)
   Give them a solid opaque background so the background
   photo doesn't bleed through and make text unreadable /
   make stacked alerts look like they overlap.
========================================================= */

div[data-testid="stAlert"] {{
    background: rgba(255, 255, 255, 0.96) !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 4px 14px rgba(0,0,0,0.25);
}}

div[data-testid="stAlert"] * {{
    text-shadow: none !important;
}}

/* Inline code / backtick text inside alerts and markdown */
code {{
    background: rgba(0, 0, 0, 0.08) !important;
    color: #182233 !important;
    padding: 2px 6px !important;
    border-radius: 5px !important;
}}

/* =========================================================
   EXPANDER ("Setup zaroori hai" box) — solid background so
   its contents (warnings) stay readable and don't blend
   into the photo behind them.
========================================================= */

[data-testid="stExpander"] {{
    background: rgba(255, 255, 255, 0.94) !important;
    border-radius: 14px !important;
    overflow: hidden;
    box-shadow: 0 6px 20px rgba(0,0,0,0.3);
}}

[data-testid="stExpander"] summary {{
    color: #182233 !important;
    text-shadow: none !important;
    font-weight: 700;
}}

[data-testid="stExpander"] summary span {{
    color: #182233 !important;
    text-shadow: none !important;
}}

/* =========================================================
   CHAT MESSAGES (AI Travel Assistant page) — same idea,
   solid readable background per message bubble.
========================================================= */

[data-testid="stChatMessage"] {{
    background: rgba(255, 255, 255, 0.94) !important;
    border-radius: 14px !important;
    padding: 10px 14px !important;
    margin-bottom: 10px !important;
    box-shadow: 0 4px 14px rgba(0,0,0,0.2);
}}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] li {{
    color: #182233 !important;
    text-shadow: none !important;
}}
</style>
""",
    unsafe_allow_html=True,
)


# =========================================================
# JSON LOADER
# =========================================================

def load_json(file_path, default):
    if not file_path.exists():
        return default
    try:
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default


# =========================================================
# LOAD DATA
# =========================================================

places = load_json(TOURIST_FILE, [])
routes_data = load_json(ROUTES_FILE, [])


# =========================================================
# GEMINI SETUP
# =========================================================
# API key kahin se bhi le sakte hain:
# 1) .streamlit/secrets.toml  ->  GEMINI_API_KEY = "..."
# 2) environment variable     ->  GEMINI_API_KEY=...

def get_gemini_api_key():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "")


GEMINI_API_KEY = get_gemini_api_key()
GEMINI_MODEL_NAME = "gemini-flash-latest"

GEMINI_READY = bool(GEMINI_AVAILABLE and GEMINI_API_KEY)

if GEMINI_READY:
    genai.configure(api_key=GEMINI_API_KEY)


# =========================================================
# RAG: RETRIEVAL
# =========================================================
# Lightweight keyword-overlap retriever — koi heavy ML
# dependency (embeddings/vector DB) ki zaroorat nahi. Yeh
# tourist_places.json ko knowledge base ki tarah use karta
# hai aur query se sabse zyada milte-julte places nikalta hai.

STOPWORDS = {
    "the", "a", "an", "is", "are", "of", "to", "in", "on", "for",
    "and", "or", "with", "me", "my", "please", "plan", "trip",
    "day", "days", "under", "budget", "want", "give", "tell",
    "about", "what", "where", "how", "can", "you", "i", "we",
    "hai", "ka", "ki", "ke", "mein", "me", "aur", "ko", "se",
    "ke liye", "chahiye", "please", "batao",
}


def tokenize(text):
    words = re.findall(r"[a-zA-Z\u0900-\u097F]+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def score_place(query_tokens, place):
    combined = " ".join([
        place.get("name", ""),
        place.get("city", ""),
        place.get("category", ""),
        place.get("description", ""),
    ])
    place_tokens = set(tokenize(combined))

    score = 0
    for token in query_tokens:
        if token in place_tokens:
            score += 2
        elif any(token in pt for pt in place_tokens):
            score += 1

    return score


def retrieve_relevant_places(question, top_k=6):
    if not places:
        return []

    query_tokens = tokenize(question)

    if not query_tokens:
        return places[:top_k]

    scored = [
        (score_place(query_tokens, place), place)
        for place in places
    ]

    scored = [item for item in scored if item[0] > 0]
    scored.sort(key=lambda item: item[0], reverse=True)

    if not scored:
        # Kuch match nahi mila to bhi kuch destinations
        # context ke liye bhej dete hain, taaki AI ekdum
        # khaali haath na rahe.
        return places[:top_k]

    return [place for _, place in scored[:top_k]]


def build_context_text(retrieved_places):
    lines = []
    for place in retrieved_places:
        lines.append(
            f"- {place.get('name', 'Unknown')} "
            f"({place.get('category', 'Travel')}, "
            f"{place.get('city', 'Madhya Pradesh')}): "
            f"{place.get('description', '')}"
        )

    city_list = ", ".join(cities)
    cab_rates = (
        "Sedan ₹300 base + ₹14/km, "
        "SUV ₹500 base + ₹18/km, "
        "Luxury ₹1000 base + ₹25/km"
    )

    context = (
        "Relevant Madhya Pradesh destinations from our database:\n"
        + "\n".join(lines)
        + f"\n\nCities available for cab-fare/route lookup: {city_list}."
        + f"\nCab fare rates: {cab_rates}."
    )

    return context


# =========================================================
# RAG: GENERATION
# =========================================================

def build_fallback_answer(question, retrieved_places):
    # No-API-key mode: Gemini ke bina bhi kaam chale, isliye
    # retrieved places ko seedha ek readable answer ki tarah
    # format kar dete hain (extractive, LLM-generated nahi).

    if not retrieved_places:
        return (
            "Mujhe iske liye matching destination nahi mila. "
            "Thoda alag tareeke se poochh ke dekhein — jaise "
            "'wildlife destinations in MP' ya 'temples near Ujjain'."
        )

    lines = [
        "🔎 **Yeh mode bina API key ke chal raha hai** — "
        "isliye seedha hamare database se matching destinations "
        "dikha raha hoon (AI-generated summary nahi):\n"
    ]

    for place in retrieved_places:
        name = place.get("name", "Unknown")
        city = place.get("city", "Madhya Pradesh")
        category = place.get("category", "Travel")
        description = place.get("description", "")
        lines.append(f"**📍 {name}** — {category}, {city}")
        if description:
            lines.append(f"  {description}")
        lines.append("")

    lines.append(
        "💡 Behtar, natural-language jawab (jaise trip planning, "
        "budget breakdown) ke liye ek free Gemini API key add karein — "
        "sidebar ke upar 'Setup zaroori hai' box mein link diya gaya hai."
    )

    return "\n".join(lines)


def ask_travel_assistant(question):
    retrieved = retrieve_relevant_places(question, top_k=6)

    if not GEMINI_READY:
        return {
            "answer": build_fallback_answer(question, retrieved),
            "sources": [place.get("name", "Unknown") for place in retrieved],
            "error": False,
        }

    context = build_context_text(retrieved)

    system_prompt = (
        "You are MP YatraAI, a friendly Madhya Pradesh travel "
        "assistant. Answer ONLY using the context provided below "
        "when it is relevant. If the context doesn't cover something, "
        "use general travel knowledge but stay focused on Madhya "
        "Pradesh. Keep answers practical: suggest destinations, rough "
        "budget in ₹, and day-wise structure when asked for a trip "
        "plan. Keep the tone warm and concise. Use Markdown formatting "
        "(bold, bullet points) for readability.\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"USER QUESTION:\n{question}"
    )

    try:
        model = genai.GenerativeModel(GEMINI_MODEL_NAME)
        response = model.generate_content(system_prompt)
        answer_text = response.text

        return {
            "answer": answer_text,
            "sources": [place.get("name", "Unknown") for place in retrieved],
            "error": False,
        }

    except Exception as error:
        return {
            "answer": f"❌ Gemini se response nahi mila.\n\nDetail: {error}",
            "sources": [],
            "error": True,
        }


# =========================================================
# CITY COORDINATES
# =========================================================

CITY_COORDINATES = {
    "Bhopal": (23.2599, 77.4126),
    "Indore": (22.7196, 75.8577),
    "Jabalpur": (23.1815, 79.9864),
    "Gwalior": (26.2183, 78.1828),
    "Ujjain": (23.1765, 75.7885),
    "Sagar": (23.8388, 78.7378),
    "Khajuraho": (24.8318, 79.9199),
    "Orchha": (25.3519, 78.6400),
    "Pachmarhi": (22.4676, 78.4346),
    "Mandu": (22.3447, 75.3957),
    "Kanha": (22.3345, 80.6115),
    "Bandhavgarh": (23.7277, 80.9640),
    "Pench": (21.7600, 79.2800),
}

cities = sorted(CITY_COORDINATES.keys())


# =========================================================
# CAB FARE
# =========================================================

def calculate_cab_fare(distance_km, cab_type):
    rates = {
        "Sedan": {"base": 300, "per_km": 14},
        "SUV": {"base": 500, "per_km": 18},
        "Luxury": {"base": 1000, "per_km": 25},
    }
    rate = rates[cab_type]
    fare = rate["base"] + distance_km * rate["per_km"]
    return round(fare)


# =========================================================
# FORMAT DURATION
# =========================================================

def format_duration(minutes):
    minutes = int(round(minutes))
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes // 60
    remaining = minutes % 60
    if remaining == 0:
        return f"{hours} hr"
    return f"{hours} hr {remaining} min"


# =========================================================
# HAVERSINE DISTANCE
# =========================================================

def haversine_km(lat1, lon1, lat2, lon2):
    radius = 6371.0
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
    )

    return radius * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# =========================================================
# GET ROUTE
# =========================================================

def get_route(source, destination):
    source_lat, source_lon = CITY_COORDINATES[source]
    destination_lat, destination_lon = CITY_COORDINATES[destination]

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{source_lon},{source_lat};{destination_lon},{destination_lat}"
    )
    params = {"overview": "full", "geometries": "geojson"}

    try:
        response = requests.get(url, params=params, timeout=12)
        response.raise_for_status()
        data = response.json()

        if data.get("code") != "Ok" or not data.get("routes"):
            raise RuntimeError("Route not returned.")

        route = data["routes"][0]
        distance_km = round(route["distance"] / 1000, 2)
        duration_minutes = round(route["duration"] / 60, 1)
        geometry = route["geometry"]

        return {
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "geometry": geometry,
            "source": "OpenStreetMap / OSRM",
            "fallback": False,
        }

    except Exception:
        straight_distance = haversine_km(
            source_lat, source_lon, destination_lat, destination_lon
        )
        road_distance = round(straight_distance * 1.25, 2)
        duration_minutes = round((road_distance / 50) * 60, 1)

        geometry = {
            "type": "LineString",
            "coordinates": [
                [source_lon, source_lat],
                [destination_lon, destination_lat],
            ],
        }

        return {
            "distance_km": road_distance,
            "duration_minutes": duration_minutes,
            "geometry": geometry,
            "source": "Local fallback estimate",
            "fallback": True,
        }


# =========================================================
# CREATE MAP
# =========================================================

def create_route_map(source, destination, route):
    source_lat, source_lon = CITY_COORDINATES[source]
    destination_lat, destination_lon = CITY_COORDINATES[destination]

    center = [
        (source_lat + destination_lat) / 2,
        (source_lon + destination_lon) / 2,
    ]

    travel_map = folium.Map(location=center, zoom_start=7, tiles="OpenStreetMap")

    folium.Marker(
        [source_lat, source_lon],
        tooltip=f"📍 {source}",
        popup=source,
        icon=folium.Icon(color="green", icon="play", prefix="fa"),
    ).add_to(travel_map)

    folium.Marker(
        [destination_lat, destination_lon],
        tooltip=f"📍 {destination}",
        popup=destination,
        icon=folium.Icon(color="red", icon="flag", prefix="fa"),
    ).add_to(travel_map)

    coordinates = route["geometry"]["coordinates"]
    route_points = [[lat, lon] for lon, lat in coordinates]

    folium.PolyLine(
        route_points,
        weight=6,
        opacity=0.8,
        tooltip=f"{source} → {destination}",
    ).add_to(travel_map)

    return travel_map


# =========================================================
# SHOW ROUTE RESULT
# =========================================================
# NOTE: results are persisted in st.session_state instead of
# being rendered only inside `if st.button(...)`. The map
# widget (st_folium) triggers its own rerun after it draws,
# and on that rerun st.button() goes back to False — so if
# rendering depended on the button click directly, the whole
# result would vanish a moment after appearing. Reading from
# session_state keeps it visible across that rerun.

def compute_route_result(source, destination, cab_type, state_key):
    with st.spinner("🗺️ Finding route..."):
        try:
            route = get_route(source, destination)
            st.session_state[state_key] = {
                "source": source,
                "destination": destination,
                "cab_type": cab_type,
                "route": route,
                "error": None,
            }
        except Exception as error:
            st.session_state[state_key] = {
                "source": source,
                "destination": destination,
                "cab_type": cab_type,
                "route": None,
                "error": str(error),
            }


def render_route_result(state_key, map_key):
    data = st.session_state.get(state_key)

    if not data:
        return

    if data["error"] or not data["route"]:
        st.error("❌ Unable to calculate route.")
        if data["error"]:
            st.caption(f"Technical detail: {data['error']}")
        return

    route = data["route"]
    cab_type = data["cab_type"]
    source = data["source"]
    destination = data["destination"]

    distance = route["distance_km"]
    duration = route["duration_minutes"]

    if cab_type:
        fare = calculate_cab_fare(distance, cab_type)
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("🛣️ Distance", f"{distance} KM")
        with m2:
            st.metric("⏱️ Travel Time", format_duration(duration))
        with m3:
            st.metric("🚕 Cab Type", cab_type)
        with m4:
            st.metric("💰 Estimated Fare", f"₹{fare:,}")
    else:
        m1, m2 = st.columns(2)
        with m1:
            st.metric("🛣️ Distance", f"{distance} KM")
        with m2:
            st.metric("⏱️ Travel Time", format_duration(duration))

    if route["fallback"]:
        st.warning(
            "⚠️ Live road routing was unavailable. "
            "Showing an approximate route estimate."
        )
    else:
        st.success("🎉 Route found successfully!")

    travel_map = create_route_map(source, destination, route)

    st.markdown("### 🗺️ Route Map")
    st_folium(travel_map, width=None, height=500, key=map_key)

    st.caption(
        f"Route source: {route['source']}. "
        "Fare is an estimated calculation."
    )


# =========================================================
# HTML CARD HELPERS
# (built as single concatenated strings — no leading
# whitespace per line — so Markdown never treats them
# as an indented code block)
# =========================================================

def render_category_card(icon_title, description):
    html = (
        '<div class="travel-card">'
        f'<div class="travel-card-title">{icon_title}</div>'
        f'<div class="travel-card-text">{description}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_destination_card(name, city, category, description):
    html = (
        '<div class="destination-card">'
        f'<div class="destination-title">📍 {name}</div>'
        f'<div class="destination-city">{city}</div>'
        f'<div class="destination-category">{category}</div>'
        f'<div class="destination-city">{description}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_place_travel_card(name, city, category, description):
    html = (
        '<div class="travel-card">'
        f'<div class="travel-card-title">📍 {name}</div>'
        '<div class="travel-card-text">'
        f"🏙️ {city}<br><br>"
        f"🏷️ {category}<br><br>"
        f"{description}"
        "</div>"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("## 🌄 MP YatraAI")
    st.write("Your smart Madhya Pradesh travel companion.")
    st.divider()

    page = st.radio(
        "🧭 Navigation",
        [
            "🏠 Home",
            "🚕 Cab Fare",
            "🏞️ Destinations",
            "🤖 AI Travel Assistant",
            "🗺️ Maps",
        ],
    )

    st.divider()
    st.caption("Explore MP • Plan Smarter • Travel Better")


# =========================================================
# HOME PAGE
# =========================================================

if page == "🏠 Home":

    st.markdown(
        '<div class="hero-title">🌄 MP YatraAI</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">Explore Madhya Pradesh Like Never Before</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-description">'
        "Discover destinations • Calculate cab fares • "
        "Plan trips • Get AI-powered recommendations"
        "</div>",
        unsafe_allow_html=True,
    )

    # EXPLORE MP
    st.markdown(
        '<div class="section-title">✨ Explore Madhya Pradesh</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)

    categories = [
        ("🏛️ Heritage", "Explore forts, temples and historical monuments."),
        ("🛕 Spiritual", "Discover famous temples and spiritual destinations."),
        ("🌳 Wildlife", "Experience Kanha, Bandhavgarh and Pench."),
        ("🏔️ Nature", "Explore waterfalls, lakes and beautiful hills."),
    ]

    for column, category in zip([c1, c2, c3, c4], categories):
        with column:
            render_category_card(category[0], category[1])

    # CAB CALCULATOR
    st.markdown(
        '<div class="section-title">🚕 Cab Fare Calculator</div>',
        unsafe_allow_html=True,
    )

    cab_col1, cab_col2, cab_col3 = st.columns(3)

    with cab_col1:
        source = st.selectbox("📍 From", cities, key="home_source")
    with cab_col2:
        destination = st.selectbox(
            "📍 Destination",
            cities,
            index=1 if len(cities) > 1 else 0,
            key="home_destination",
        )
    with cab_col3:
        cab_type = st.selectbox(
            "🚕 Cab Type", ["Sedan", "SUV", "Luxury"], key="home_cab"
        )

    if st.button("🚗 Calculate Fare", key="home_calculate", use_container_width=True):
        if source == destination:
            st.warning("⚠️ Please select different locations.")
        else:
            compute_route_result(source, destination, cab_type, "home_route_result")

    render_route_result("home_route_result", "home_map")

    # POPULAR DESTINATIONS
    st.markdown(
        '<div class="section-title">🏞️ Popular Destinations</div>',
        unsafe_allow_html=True,
    )

    if places:
        destination_columns = st.columns(3)

        for index, place in enumerate(places):
            name = place.get("name", "Unknown")
            city = place.get("city", "Madhya Pradesh")
            category = place.get("category", "Travel")
            description = place.get("description", "")

            with destination_columns[index % 3]:
                render_destination_card(name, city, category, description)
    else:
        st.info(
            "No destination data found. "
            "Please add data to Data/tourist_places.json."
        )

    # AI CARD
    st.markdown(
        '<div class="ai-card">'
        '<div class="ai-title">🤖 AI Travel Assistant</div>'
        '<div class="ai-text">Ask anything about travelling in Madhya Pradesh.</div>'
        '<div class="ai-text">Example: "Plan a 5-day MP trip under ₹30,000."</div>'
        "</div>",
        unsafe_allow_html=True,
    )


# =========================================================
# CAB FARE PAGE
# =========================================================

elif page == "🚕 Cab Fare":

    st.title("🚕 Cab Fare Calculator")
    st.write("Calculate estimated fare using route distance.")

    c1, c2, c3 = st.columns(3)

    with c1:
        source = st.selectbox("📍 From", cities, key="cab_source")
    with c2:
        destination = st.selectbox(
            "📍 Destination",
            cities,
            index=1 if len(cities) > 1 else 0,
            key="cab_destination",
        )
    with c3:
        cab_type = st.selectbox(
            "🚕 Cab Type", ["Sedan", "SUV", "Luxury"], key="cab_type"
        )

    if st.button("🚗 Calculate Fare", key="cab_calculate", use_container_width=True):
        if source == destination:
            st.warning("⚠️ Please select different cities.")
        else:
            compute_route_result(source, destination, cab_type, "cab_route_result")

    render_route_result("cab_route_result", "cab_map")


# =========================================================
# DESTINATIONS PAGE
# =========================================================

elif page == "🏞️ Destinations":

    st.title("🏞️ Explore Madhya Pradesh")
    st.write("Discover heritage, spiritual, wildlife and natural destinations.")

    selected_category = st.selectbox(
        "Filter by category",
        ["All", "Heritage", "Spiritual", "Wildlife", "Nature"],
    )

    filtered_places = places
    if selected_category != "All":
        filtered_places = [
            place for place in places if place.get("category") == selected_category
        ]

    if filtered_places:
        cols = st.columns(3)

        for index, place in enumerate(filtered_places):
            with cols[index % 3]:
                render_place_travel_card(
                    place.get("name", "Unknown"),
                    place.get("city", "Madhya Pradesh"),
                    place.get("category", "Travel"),
                    place.get("description", ""),
                )
    else:
        st.info("No destinations found.")


# =========================================================
# AI TRAVEL ASSISTANT
# =========================================================

elif page == "🤖 AI Travel Assistant":

    st.title("🤖 AI Travel Assistant")
    st.write(
        "Aapka Madhya Pradesh travel assistant"
    )

    if not GEMINI_READY:
        with st.expander("ℹ️ Basic mode active (bina API key ke)", expanded=False):
            st.info(
                "Abhi aap **fallback mode** mein hain — questions ka "
                "jawab hamare destination database se seedha diya "
                "jaayega (AI-generated nahi, sirf matching results)."
            )
            if not GEMINI_AVAILABLE:
                st.caption(
                    "Extra: `google-generativeai` package bhi installed "
                    "nahi hai — `pip install google-generativeai` se "
                    "install karein jab API key add karein."
                )
            st.caption(
                "Behtar, natural-language jawab ke liye free Gemini "
                "API key add karein: https://aistudio.google.com/apikey "
                "— fir `.streamlit/secrets.toml` mein "
                "`GEMINI_API_KEY = \"your-key\"` daal dein."
            )

    if "ai_chat_history" not in st.session_state:
        st.session_state["ai_chat_history"] = []

    # Purani conversation dikhao
    for entry in st.session_state["ai_chat_history"]:
        with st.chat_message("user"):
            st.markdown(entry["question"])
        with st.chat_message("assistant"):
            st.markdown(entry["answer"])
            if entry["sources"]:
                st.caption("📍 Sources: " + ", ".join(entry["sources"]))

    question = st.chat_input(
        "Poochhiye: 'Plan a 5-day MP trip under ₹30,000' ya "
        "'Bandhavgarh mein kya dekhein?'"
    )

    if question:
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("🤖 Thinking..."):
                result = ask_travel_assistant(question)
            st.markdown(result["answer"])
            if result["sources"]:
                st.caption("📍 Sources: " + ", ".join(result["sources"]))

        st.session_state["ai_chat_history"].append({
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
        })

    if st.session_state["ai_chat_history"]:
        if st.button("🗑️ Clear chat", key="clear_ai_chat"):
            st.session_state["ai_chat_history"] = []
            st.rerun()


# =========================================================
# MAP PAGE
# =========================================================

elif page == "🗺️ Maps":

    st.title("🗺️ MP Travel Maps")
    st.write("Select two cities to view their route.")

    c1, c2 = st.columns(2)

    with c1:
        source = st.selectbox("📍 From", cities, key="map_source")
    with c2:
        destination = st.selectbox(
            "📍 Destination",
            cities,
            index=1 if len(cities) > 1 else 0,
            key="map_destination",
        )

    if st.button("🗺️ Show Route", use_container_width=True, key="show_route"):
        if source == destination:
            st.warning("⚠️ Please select different locations.")
        else:
            compute_route_result(source, destination, None, "maps_route_result")

    render_route_result("maps_route_result", "maps_page")


# =========================================================
# FOOTER
# =========================================================

st.divider()
st.markdown("### 🌄 MP YatraAI")
st.write("Explore Madhya Pradesh • Plan Smarter • Travel Better")