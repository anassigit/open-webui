import os
import requests
from dotenv import load_dotenv
from fastapi import APIRouter

# Load environment variables
load_dotenv()
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

router = APIRouter()

# ==========================
# Helper functions
# ==========================
def call_google_places(query: str, max_results: int = 5):
    """Panggil Google Places Text Search API dan ambil hasil."""
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {"query": query, "key": GOOGLE_MAPS_API_KEY}
    resp = requests.get(url, params=params).json()
    print(resp) 
    status = resp.get("status")
    if status != "OK":
        return []
    results = resp.get("results", [])[:max_results]
    return results

def call_place_details(place_id: str):
    """Panggil Google Place Details API untuk dapatkan telepon, website, dll."""
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {"place_id": place_id, "key": GOOGLE_MAPS_API_KEY, "fields": "formatted_phone_number,website"}
    resp = requests.get(url, params=params).json()
    result = resp.get("result", {})
    return {
        "phone": result.get("formatted_phone_number"),
        "website": result.get("website")
    }

def format_place_friendly(results: list):
    """Format hasil Google Places jadi teks friendly."""
    if not results:
        return {"text": "Maaf, tidak ada hasil ditemukan."}

    text_output = ""
    for place in results:
        place_id = place.get("place_id")
        details = call_place_details(place_id) if place_id else {}
        name = place.get("name", "Unknown")
        address = place.get("formatted_address", "Alamat tidak tersedia")
        rating = place.get("rating", "-")
        types = ", ".join(place.get("types", []))
        text_output += f"☕ {name}\n📍 {address}\n⭐ Rating: {rating}\nKategori: {types}\n"
        if details.get("phone"):
            text_output += f"📞 {details['phone']}\n"
        if details.get("website"):
            text_output += f"🌐 {details['website']}\n"
        text_output += "----\n"

    return {"text": text_output}

def call_google_directions(origin: str, destination: str):
    """Panggil Google Directions API dan ambil rute pertama."""
    url = "https://maps.googleapis.com/maps/api/directions/json"
    params = {"origin": origin, "destination": destination, "key": GOOGLE_MAPS_API_KEY}
    resp = requests.get(url, params=params).json()
    return resp

def format_directions_friendly(resp: dict, max_steps: int = 5):
    """Format hasil Google Directions jadi teks friendly."""
    routes = resp.get("routes")
    if not routes:
        return {"text": "Maaf, rute tidak ditemukan."}

    leg = routes[0]["legs"][0]
    text = (
        f"Rute dari {leg['start_address']} ke {leg['end_address']}\n"
        f"Jarak: {leg['distance']['text']}, perkiraan waktu: {leg['duration']['text']}\n"
        "Langkah-langkah:\n"
    )
    for idx, step in enumerate(leg["steps"][:max_steps], start=1):
        instr = (
            step.get("html_instructions", "")
            .replace("<b>", "")
            .replace("</b>", "")
            .replace("<div>", " ")
            .replace("</div>", "")
        )
        dist = step.get("distance", {}).get("text", "-")
        dur = step.get("duration", {}).get("text", "-")
        text += f"{idx}. {instr} ({dist}, {dur})\n"

    return {"text": text}

# ==========================
# API Endpoints
# ==========================
@router.get("/maps/place")
def get_place(query: str):
    """Cari tempat berdasarkan query (contoh: 'coffee shop in Jakarta')"""
    results = call_google_places(query)
    return {"status": "success", "results": results}

@router.get("/maps/place-friendly")
def get_place_friendly(query: str):  # Pastikan type hint str
    """Hasil tempat dalam format friendly / mudah dibaca"""
    print(f"Received query: {query}, type: {type(query)}")  # Debug
    results = call_google_places(query)
    return format_place_friendly(results)

@router.get("/maps/directions")
def get_directions(origin: str, destination: str):
    """Dapatkan directions dari origin ke destination"""
    resp = call_google_directions(origin, destination)
    return {"status": "success", "routes": resp.get("routes", [])}

@router.get("/maps/directions-friendly")
def get_directions_friendly(origin: str, destination: str):
    """Directions friendly (lebih manusiawi)"""
    resp = call_google_directions(origin, destination)
    return format_directions_friendly(resp)
