# CineScope

CineScope is a beginner-friendly Django movie discovery site. It uses Django templates and Bootstrap 5, SQLite for personal watchlists, TMDB for movie information, and YouTube's privacy-enhanced embed player for trailers. The TMDB API key stays on the Django server and is never sent to the browser.

## Project structure

- `manage.py` — Django command-line entry point.
- `movie_discovery/settings.py` and `urls.py` — project configuration and top-level routes.
- `movies/services.py` — small, cached TMDB API client and image URL helper.
- `movies/views.py` — homepage, search, discovery, detail, account, and watchlist request handling.
- `movies/models.py` — the user's saved movie record and its duplicate-prevention constraint.
- `movies/forms.py` — registration form using Django password validation.
- `movies/templates/movies/` — Django-rendered pages and a reusable movie card grid.
- `movies/static/` — responsive visual styling and trailer dialog behavior.

## Setup on Windows 11 (Command Prompt)

1. Install Python 3.10 or newer from python.org and open this folder in VS Code.
2. In Command Prompt, change to the project folder and create/activate a virtual environment:

   ```bat
   cd C:\Users\Aspire\OneDrive\Documents\movie_discovery
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bat
   py -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Get a TMDB API key: create/sign in to an account at [themoviedb.org](https://www.themoviedb.org/), open account Settings → API, and request an API key for developer use. TMDB may require you to describe the academic project.
5. Copy `.env.example` to `.env` (in Command Prompt: `copy .env.example .env`) and edit `.env` in VS Code. Set `TMDB_API_KEY` to the API key. Replace `DJANGO_SECRET_KEY` with a long random value. Keep `.env` private; it is excluded from Git.
6. Create the SQLite tables and an optional admin account:

   ```bat
   py manage.py migrate
   py manage.py createsuperuser
   ```

7. Start the development server and open the shown address (normally http://127.0.0.1:8000/):

   ```bat
   py manage.py runserver
   ```

## Feature walkthrough

- **Home:** the spotlight is the first current trending movie; sections show weekly trending, popular, top-rated, and upcoming titles.
- **Explore:** choose a TMDB collection and a genre. Genre selections use TMDB's `discover/movie` endpoint and the genre menu is fetched from TMDB. Pagination uses TMDB's page number.
- **Search:** use the top search box; an empty query and no matches each have a friendly message.
- **Movie details:** the detail endpoint is combined with credits, videos, and recommendations. The page shows cast, director, companies, and a trailer button when a YouTube trailer exists.
- **Trailer:** the modal embeds the selected YouTube video using `youtube-nocookie.com`; playback controls and fullscreen are provided by YouTube. CineScope does not download or host films.
- **Accounts/watchlist:** register or log in to save a title. The watchlist route requires login, and each record is scoped to its owner. Add/remove forms use POST and CSRF protection.
- **Admin:** at `/admin/`, a superuser can inspect watchlist records.

## Check the app

With the virtual environment active, run:

```bat
py manage.py check
py manage.py test
```

Then manually open Home, Explore (including a genre filter and next page), search for a title and an unlikely title, register, add/remove a watchlist item, revisit the private watchlist, and open a movie with/without a trailer. TMDB-backed pages require internet access and a valid API key. The site shows a setup/availability message if TMDB is not configured or cannot be reached.

## Notes

The default settings are for local development. Before publishing, set `DEBUG=False`, configure a strong secret key and real allowed hosts, and follow Django's deployment checklist. Movie metadata and poster artwork belong to TMDB and its providers; use them according to TMDB's terms and attribution requirements.
