from datetime import date
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import RegisterForm
from .models import Watchlist
from .services import TMDBError, genres, image_url, movie_details, movie_list, tmdb_get


def _movie_context(request, movies):
    saved = set(Watchlist.objects.filter(user=request.user).values_list("tmdb_id", flat=True)) if request.user.is_authenticated else set()
    for movie in movies:
        movie["poster_url"] = image_url(movie.get("poster_path"))
        movie["year"] = (movie.get("release_date") or "")[:4]
        movie["saved"] = movie.get("id") in saved
    return movies


def _error_context(error):
    return {"api_error": str(error)}


def home(request):
    context = {}
    try:
        trending = movie_list("trending/movie/week")
        context.update(trending=_movie_context(request, trending), popular=_movie_context(request, movie_list("movie/popular")), top_rated=_movie_context(request, movie_list("movie/top_rated")), upcoming=_movie_context(request, movie_list("movie/upcoming")))
        context["hero"] = trending[0] if trending else None
        if context["hero"]:
            context["hero"]["backdrop_url"] = image_url(context["hero"].get("backdrop_path"), "original")
    except TMDBError as exc:
        context.update(_error_context(exc))
    return render(request, "movies/home.html", context)


def explore(request):
    page = max(1, int(request.GET.get("page", "1")) if request.GET.get("page", "1").isdigit() else 1)
    selected_genre = request.GET.get("genre", "")
    category = request.GET.get("category", "popular")
    endpoints = {"popular": "movie/popular", "trending": "trending/movie/week", "top-rated": "movie/top_rated", "upcoming": "movie/upcoming"}
    try:
        all_genres = genres()
        params = {"with_genres": selected_genre} if selected_genre.isdigit() else {}
        endpoint = "discover/movie" if selected_genre.isdigit() else endpoints.get(category, "movie/popular")
        data = tmdb_get(endpoint, {"page": page, **params})
        movies = _movie_context(request, data.get("results", []))
        context = {"movies": movies, "genres": all_genres, "selected_genre": selected_genre, "category": category, "page": page, "has_next": page < data.get("total_pages", 1)}
    except TMDBError as exc:
        context = {"genres": [], "movies": [], "api_error": str(exc), "category": category, "page": page}
    return render(request, "movies/explore.html", context)


def search(request):
    query = request.GET.get("q", "").strip()
    context = {"query": query, "movies": []}
    if query:
        try:
            context["movies"] = _movie_context(request, movie_list("search/movie", query=query, include_adult="false"))
        except TMDBError as exc:
            context.update(_error_context(exc))
    elif request.GET:
        context["empty_query"] = True
    return render(request, "movies/search_results.html", context)


def movie_detail(request, movie_id):
    try:
        movie = movie_details(movie_id)
        movie["poster_url"] = image_url(movie.get("poster_path"))
        movie["backdrop_url"] = image_url(movie.get("backdrop_path"), "original")
        movie["saved"] = request.user.is_authenticated and Watchlist.objects.filter(user=request.user, tmdb_id=movie_id).exists()
        credits = movie.get("credits", {})
        movie["cast"] = credits.get("cast", [])[:10]
        movie["director"] = next((person["name"] for person in credits.get("crew", []) if person.get("job") == "Director"), "Not listed")
        movie["trailer"] = next((video for video in movie.get("videos", {}).get("results", []) if video.get("site") == "YouTube" and video.get("type") == "Trailer" and video.get("official")), None) or next((video for video in movie.get("videos", {}).get("results", []) if video.get("site") == "YouTube" and video.get("type") == "Trailer"), None)
        movie["recommendations"] = _movie_context(request, movie.get("recommendations", {}).get("results", [])[:8])
        return render(request, "movies/movie_details.html", {"movie": movie})
    except TMDBError as exc:
        return render(request, "movies/movie_details.html", {"api_error": str(exc)}, status=503)


@login_required
@require_POST
def toggle_watchlist(request, movie_id):
    movie = Watchlist.objects.filter(user=request.user, tmdb_id=movie_id).first()
    if movie:
        movie.delete()
        messages.success(request, "Removed from your watchlist.")
    else:
        try:
            info = movie_details(movie_id)
            release = info.get("release_date") or None
            Watchlist.objects.create(user=request.user, tmdb_id=movie_id, title=info.get("title", "Untitled"), poster_path=info.get("poster_path") or "", release_date=date.fromisoformat(release) if release else None, rating=info.get("vote_average") or 0)
            messages.success(request, "Added to your watchlist.")
        except IntegrityError:
            messages.info(request, "That movie is already in your watchlist.")
        except TMDBError as exc:
            messages.error(request, str(exc))
    next_url = request.POST.get("next")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("movie_detail", movie_id=movie_id)


@login_required
def watchlist(request):
    return render(request, "movies/watchlist.html", {"movies": request.user.watchlist.all()})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to CineScope — your account is ready.")
        return redirect("home")
    return render(request, "movies/register.html", {"form": form})
