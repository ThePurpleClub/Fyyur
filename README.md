# Fyyur

**Live demo:** [https://fyyur-pvcv.onrender.com](https://fyyur-pvcv.onrender.com)

Hosted on Render's free tier, so the first load after inactivity can take ~30-60 seconds to wake up.

Fyyur is a small site where musical venues and artists find each other and list shows. You can post a venue or an artist, search the listings, open a detail page, and schedule a show by artist id and venue id.

The project started as the Udacity Fyyur Flask and PostgreSQL assignment. The pages, forms, and Bootstrap layout are unchanged. Listings are stored in PostgreSQL through SQLAlchemy and Flask-Migrate.

## Features

- Venues are grouped by city, state, and country.
- Artists and venues each have a detail page. Shows on that page are split into upcoming and past by start time.
- Search matches a name, city, or state. Matching is partial and case-insensitive.
- Create a venue, an artist, or a show. A link can be left blank; if you fill one in, it must be a URL.
- Edit a venue or an artist. The form is filled with the current values. Fields the edit page does not show, such as a venue's genres, stay as they are.
- Delete a venue, artist, or show with `POST` or `DELETE` on `/venues/<id>/delete`, `/artists/<id>/delete`, or `/shows/delete/<venue_id>/<artist_id>`. Deleting a venue or artist also deletes that record's shows.

## Screenshots

Home:

![Fyyur home page](docs/home.webp)

Venues, grouped by city:

![Venues grouped by city, state, and country](docs/venues.webp)

## Requirements

- Python 3.10 or newer (developed against 3.12)
- PostgreSQL 13 or newer

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a database and a user that matches the connection string you put in `.env`. For the local values in `.env.example`:

```bash
sudo -u postgres psql -c "CREATE USER fyyur WITH PASSWORD 'fyyur';"
sudo -u postgres psql -c "CREATE DATABASE fyyur OWNER fyyur;"
```

Copy the example environment file and change the secret before you use this anywhere but your own machine:

```bash
cp .env.example .env
```

| Variable | Purpose |
| --- | --- |
| `FLASK_APP` | Application module. Set to `app.py`. |
| `FLASK_DEBUG` | `1` turns on the Flask debugger. Use `0` outside local development. |
| `SECRET_KEY` | Signs session cookies and the form CSRF token. |
| `DATABASE_URL` | PostgreSQL URL, for example `postgresql://fyyur:fyyur@localhost:5432/fyyur`. A `postgres://` URL is accepted. The app connects with psycopg2. |
| `PORT` | Port used by `python app.py`. Defaults to `5000`. |

The app reads these from the environment and from a `.env` file in the project root. Do not commit `.env`.

## Migrations

Schema changes live in `migrations/` and are applied with Flask-Migrate:

```bash
export FLASK_APP=app.py
flask db upgrade
```

To generate a new revision after you change `models.py`:

```bash
flask db migrate -m "Describe the change"
flask db upgrade
```

The committed revision creates `venues`, `artists`, and `shows`. It replaces the older revisions, which did not match the models (they altered columns that had never been created, and added an unused `haha` column). Point a new empty database at this project and run `flask db upgrade`. If you still have a database built from those old revisions, drop it and create it again before upgrading.

## Run

```bash
flask --app app seed    # optional sample venues, artists, and shows
python app.py
```

Open [http://localhost:5000](http://localhost:5000).

`flask --app app run --debug` starts the same app. `flask seed` does nothing when the database already has venues.

## Deploy to Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/ThePurpleClub/Fyyur)

`render.yaml` describes a free Python web service and a free Render Postgres database. Render generates `SECRET_KEY` and sets `DATABASE_URL` from that database. The app accepts both `postgres://` and `postgresql://` and connects with psycopg2. Gunicorn listens on `0.0.0.0:$PORT`.

Each deploy runs `scripts/render-release.sh` after install: `flask db upgrade`, then `flask seed`. The seed loads sample venues, artists, and shows only when the database has no venues, so a redeploy does not duplicate them. Free web services cannot use a pre-deploy command, which is why this runs in the build.

After this change is on `master`:

1. Click the **Deploy to Render** button above, or open [https://render.com/deploy?repo=https://github.com/ThePurpleClub/Fyyur](https://render.com/deploy?repo=https://github.com/ThePurpleClub/Fyyur).
2. Sign in to Render. If GitHub is not connected yet, allow Render to read `ThePurpleClub/Fyyur`.
3. Review the Blueprint. It should list a free web service named `fyyur` and a free Postgres database named `fyyur-db`. You do not type `DATABASE_URL` or `SECRET_KEY`.
4. Click **Deploy Blueprint**.

When the web service is live, open its `onrender.com` address. The current live demo is [https://fyyur-pvcv.onrender.com](https://fyyur-pvcv.onrender.com). A free web service sleeps after about 15 minutes without traffic, and the next visit can take about a minute to wake. A free database expires 30 days after it is created. Pushes to `master` deploy again on their own.

## Project layout

```
app.py            Application factory, template filters, error pages
config.py         Environment-based settings
models.py         Venue, Artist, and Show
forms.py          Create and edit forms
routes.py         Page and form handlers
seed.py           Sample data
scripts/          Render release script (migrate, then seed if empty)
render.yaml       Render Blueprint (free web service and Postgres)
migrations/       Alembic revisions
templates/        Jinja pages, forms, and layouts
static/           CSS, JavaScript, and images
docs/             Screenshots used in this README
```

Show times on a detail page use the `datetime` template filter (`full` or `medium`), which formats values with Babel.
