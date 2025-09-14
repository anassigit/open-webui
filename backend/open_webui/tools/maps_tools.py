from open_webui.tools import register_tool
import requests

BASE_URL = "http://localhost:8000/api/maps"

@register_tool
def search_place(query: str) -> str:
    """
    Cari lokasi berdasarkan query.
    Contoh: 'coffee shop in Jakarta'
    """
    res = requests.get(f"{BASE_URL}/place", params={"query": query})
    data = res.json()
    if "results" in data and data["results"]:
        first = data["results"][0]
        return f"{first['name']} - {first.get('formatted_address', '')}"
    return "Tidak ada hasil ditemukan."


@register_tool
def get_directions(origin: str, destination: str) -> str:
    """
    Ambil directions dari origin ke destination.
    """
    res = requests.get(f"{BASE_URL}/directions", params={
        "origin": origin,
        "destination": destination
    })
    data = res.json()
    if "routes" in data and data["routes"]:
        legs = data["routes"][0]["legs"][0]
        return f"Jarak: {legs['distance']['text']} | Durasi: {legs['duration']['text']}"
    return "Tidak ada rute ditemukan."
