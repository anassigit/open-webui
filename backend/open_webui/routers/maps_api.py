import os
import requests
from dotenv import load_dotenv
from fastapi import APIRouter

# load .env
load_dotenv()

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

router = APIRouter()

@router.get("/maps/place")
def get_place(query: str):
    """
    Cari tempat berdasarkan query (contoh: 'coffee shop in Jakarta')
    """
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {
        "query": query,
        "key": GOOGLE_MAPS_API_KEY
    }
    response = requests.get(url, params=params)
    return response.json()


@router.get("/maps/directions")
def get_directions(origin: str, destination: str):
    """
    Dapatkan directions dari origin ke destination
    """
    url = "https://maps.googleapis.com/maps/api/directions/json"
    params = {
        "origin": origin,
        "destination": destination,
        "key": GOOGLE_MAPS_API_KEY
    }
    response = requests.get(url, params=params)
    return response.json()
