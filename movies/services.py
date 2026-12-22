"""Small TMDB client. Responses are cached briefly to avoid repeat API calls."""
import hashlib
import requests
from django.conf import settings
from django.core.cache import cache

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE = "https://image.tmdb.org/t/p/"


class TMDBError(Exception):
    pass


def tmdb_get(path, params=None):
    if not settings.TMDB_API_KEY:
        raise TMDBError("TMDB is not configured yet. Add your API key to the .env file and restart the server.")
    params = {**(params or {}), "api_key": settings.TMDB_API_KEY}
    # Hash parameters so credentials never appear in cache keys or cache logs.
    cache_fingerprint = hashlib.sha256(repr(sorted(params.items())).encode("utf-8")).hexdigest()
    key = f"tmdb:{path}:{cache_fingerprint}"
    cached = cache.get(key)
    if cached is not None:
        return cached
    try:
        response = requests.get(f"{BASE_URL}/{path.lstrip('/')}", params=params, timeout=8)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise TMDBError("We couldn't reach TMDB right now. Please try again in a moment.") from exc
    cache.set(key, data, 300)
    return data


def image_url(path, size="w500"):
    return f"{IMAGE_BASE}{size}{path}" if path else ""


def movie_list(endpoint, page=1, **params):
    return tmdb_get(endpoint, {"page": page, **params}).get("results", [])


def genres():
    return tmdb_get("genre/movie/list").get("genres", [])


def movie_details(movie_id):
    return tmdb_get(f"movie/{movie_id}", {"append_to_response": "credits,videos,recommendations,similar"})
