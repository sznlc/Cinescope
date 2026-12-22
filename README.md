# CineScope

CineScope is a beginner-friendly Django movie discovery site. It uses Django templates and Bootstrap 5, SQLite for local watchlists, PostgreSQL when `DATABASE_URL` is set (Neon on Render), TMDB for movie information, and YouTube's privacy-enhanced embed player for trailers. The TMDB API key stays on the Django server and is never sent to the browser.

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
5. If you do not already have a `.env`, copy `.env.example` to `.env` (Command Prompt: `copy .env.example .env`). If `.env` already exists, keep it and edit only the values you need. Set `TMDB_API_KEY` to your key. For local SQLite, leave `DATABASE_URL` blank. Keep `.env` private; it is excluded from Git.
6. Create the local SQLite tables and an optional admin account:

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

## Free deployment: Render + Neon

This setup uses a **Render Free Web Service** plus a **Neon Free PostgreSQL project**. It does not create a Render database, disk, paid resource, or local database in production. Free services have limits: Render sleeps an idle free web service and its filesystem is ephemeral; Neon Free has compute/storage/network quotas and can suspend compute after quota is exceeded. Check current plan limits before relying on the site. See [Render free instance limits](https://render.com/docs/free) and [Neon plans](https://neon.com/docs/introduction/plans).

### 1. Push the project to Git

Render deploys from a connected Git repository. Ensure `.env` is not committed; `.gitignore` excludes it. Do not put the TMDB key, database URL, or production secret in source control.

### 2. Create the Neon free database

1. Create/sign in to a Neon account and create a project on the **Free** plan.
2. In the Neon project, click **Connect**, choose the project's primary branch/database, and copy the PostgreSQL connection string. Neon requires TLS; the connection string should include an SSL mode such as `sslmode=require` (Neon also documents `verify-full`).
3. Keep this string private. It contains the database username and password. Do not put it in the repository.

Neon requires encrypted connections; see [Neon's secure connection instructions](https://neon.com/docs/connect/connect-securely). The app parses this value with `dj-database-url` and loads PostgreSQL through `psycopg[binary]` whenever `DATABASE_URL` is non-empty. Without it, Django uses local SQLite.

### 3. Create the Render free web service

1. In Render, choose **New → Web Service**, connect the Git repository, select the project branch, and choose the **Free** instance type.
2. Set **Root Directory** to the repository root (the folder containing `manage.py`). Set **Runtime/Language** to Python.
3. Set **Build Command** exactly to:

   ```sh
   pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --no-input
   ```

   This installs dependencies, applies database migrations to Neon, and collects static files for WhiteNoise on every build.
4. Set **Start Command** exactly to:

   ```sh
   gunicorn movie_discovery.wsgi:application
   ```

   This is also the command in `Procfile`.
5. In Render's **Environment** settings, add the variables below. Render provides your service hostname in the service details after creation; use that exact hostname.

| Name | Value |
| --- | --- |
| `DATABASE_URL` | The private Neon PostgreSQL connection string copied in step 2. |
| `DJANGO_SECRET_KEY` | Generate a new long random secret; do not reuse the local `.env` value. |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | Your Render hostname only, e.g. `your-cinescope-name.onrender.com` (no `https://`). |
| `CSRF_TRUSTED_ORIGINS` | The full HTTPS origin, e.g. `https://your-cinescope-name.onrender.com`. |
| `SECURE_SSL_REDIRECT` | `True` |
| `TMDB_API_KEY` | Your private TMDB API key. |

Do not set `DATABASE_NAME` on Render; it is only the optional SQLite filename for local development. `DATABASE_URL` selects Neon instead. Redeploy after saving environment variables so the build can run migrations against Neon.

### 4. Verify the deployment

After Render reports a successful deploy, open the `onrender.com` URL and try the home page, search, registration/login, and watchlist. Render Free does not provide shell/one-off-job access. To create a Django admin account, open a fresh Windows Command Prompt in the project folder, set the production values for that one terminal session, then create the user against Neon:

```bat
set "DATABASE_URL=paste-your-private-Neon-connection-string-here"
set "DJANGO_SECRET_KEY=the-same-production-secret-used-on-Render"
set "DEBUG=False"
set "ALLOWED_HOSTS=your-cinescope-name.onrender.com"
set "CSRF_TRUSTED_ORIGINS=https://your-cinescope-name.onrender.com"
set "SECURE_SSL_REDIRECT=True"
py manage.py createsuperuser
```

The quoted `set` form safely handles `&` characters in a connection URL. These commands do not edit `.env`. Close that Command Prompt when done, and never run local migrations against the production database accidentally.

The Render Free web service may take about a minute to wake after idle time. The database stays on Neon rather than Render's ephemeral filesystem, so redeploys/spin-down do not erase watchlists. Neon Free can scale compute to zero and has monthly allowances; see its [current free plan quotas](https://neon.com/docs/introduction/plans). `SECURE_HSTS_INCLUDE_SUBDOMAINS` and `SECURE_HSTS_PRELOAD` remain `False` by default; enable them only if every subdomain is permanently HTTPS-ready.
