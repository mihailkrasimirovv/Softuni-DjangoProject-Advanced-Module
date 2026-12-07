# TrailMates

A small community site for hikers, built with Django and Django REST Framework.
Visitors can browse hiking trails and planned group hikes. Registered members can add
trails, plan hikes, join other people's hikes and write reviews.

**Live site:** https://trailmates-5smm.onrender.com  
(free hosting – the first request after a pause can take up to a minute)

## Features

- **Public section** – home page, trail list with search / filters / sorting, trail details,
  explore by region or tag, hike list and hike details, about page, REST API (read only).
- **Private section** – personal page, profile (view / edit / delete), adding and managing
  trails, hikes and reviews, joining and leaving hikes.
- **Registration, login and logout** with a custom user model (`accounts.AppUser`).
- **Two user groups**, created automatically after `migrate`:
  - `Moderators` – may edit and delete any trail, hike and review;
  - `Content Editors` – may manage regions and tags in the admin site.
- **Full CRUD** for trails, hikes and reviews, each manageable by its owner,
  with a confirmation page before every delete.
- **REST API** (`/api/trails/`, `/api/trails/<id>/`, `/api/hikes/`).
- **Asynchronous tasks** with Celery – welcome email, notification to the hike organizer,
  and a daily scheduled reminder for tomorrow's hikes.
- **Custom error pages** – 403, 404 and 500.
- **52 automated tests.**

## Project structure

| Folder        | Responsibility                                                              |
|---------------|-----------------------------------------------------------------------------|
| `trailmates/` | Project settings, main URLs, Celery configuration                           |
| `common/`     | Home and about pages, shared validators, form mixin, template tags, filters |
| `accounts/`   | Custom user model, registration, login, profile, user groups, welcome email |
| `trails/`     | `Region`, `Tag` and `Trail` models, trail pages, filter form                |
| `hikes/`      | `Hike` model, hike pages, join / leave, email tasks                         |
| `reviews/`    | `Review` model and review pages                                             |
| `api/`        | Serializers, permissions and API views (Django REST Framework)              |
| `templates/`  | All HTML templates (`base.html`, `partials/`, one folder per app)           |
| `static/`     | CSS and images                                                              |

### Database models

| Model     | Relationships                                                                    |
|-----------|----------------------------------------------------------------------------------|
| `AppUser` | extends Django's `AbstractUser` (adds `city`, `bio`, `avatar`, unique `email`)   |
| `Region`  | –                                                                                |
| `Tag`     | –                                                                                |
| `Trail`   | many-to-one: `region`, `owner`; many-to-many: `tags`                             |
| `Hike`    | many-to-one: `trail`, `organizer`; many-to-many: `participants`                  |
| `Review`  | many-to-one: `trail`, `author`; one review per user per trail                    |

## Setup

Requirements: Python 3.12 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS

# 2. Install the dependencies
pip install -r requirements.txt

# 3. (Optional) create the .env file – see "Environment variables" below
copy .env.example .env          # Windows
cp .env.example .env            # Linux / macOS

# 4. Create the database tables, the starting regions/tags and the user groups
python manage.py migrate

# 5. Create an administrator
python manage.py createsuperuser

# 6. Start the site
python manage.py runserver
```

Open http://127.0.0.1:8000/ – the admin site is at http://127.0.0.1:8000/admin/.

The project runs with the default configuration: without a `.env` file it uses SQLite,
prints emails in the console and runs the Celery tasks immediately.

### Dependencies

| Package               | Used for                                   |
|-----------------------|--------------------------------------------|
| Django                | the web framework                          |
| djangorestframework   | the REST API                               |
| celery, redis, packaging | asynchronous and scheduled tasks        |
| python-dotenv         | reading the `.env` file                    |
| pillow                | image uploads                              |
| whitenoise            | serving static files                       |
| psycopg               | PostgreSQL driver                          |
| gunicorn              | production web server (Linux)              |

## Environment variables

All of them are optional locally. Sample file: [`.env.example`](.env.example).

| Variable               | Default                          | Meaning                                                   |
|------------------------|----------------------------------|-----------------------------------------------------------|
| `DEBUG`                | `True`                           | Set to `False` in production                              |
| `SECRET_KEY`           | random key on every start        | Django secret key – always set it in production           |
| `ALLOWED_HOSTS`        | `localhost,127.0.0.1`            | Comma-separated host names                                |
| `CSRF_TRUSTED_ORIGINS` | empty                            | e.g. `https://your-app.onrender.com`                      |
| `USE_HTTPS`            | `False`                          | `True` when deployed: secure cookies, HTTPS redirect, HSTS |
| `DB_NAME`              | empty → SQLite                   | PostgreSQL database name; when set, PostgreSQL is used    |
| `DB_USER`              | `postgres`                       | PostgreSQL user                                           |
| `DB_PASSWORD`          | empty                            | PostgreSQL password                                       |
| `DB_HOST`              | `localhost`                      | PostgreSQL host                                           |
| `DB_PORT`              | `5432`                           | PostgreSQL port                                           |
| `CELERY_BROKER_URL`    | empty → tasks run immediately    | e.g. `redis://localhost:6379/0`                           |
| `EMAIL_BACKEND`        | console backend                  | Django email backend                                      |
| `DEFAULT_FROM_EMAIL`   | `noreply@trailmates.local`       | Sender address                                            |

No credentials are needed for local testing. Create your own administrator with
`python manage.py createsuperuser`, and add users to the groups from the admin site.

### Using PostgreSQL

Create an empty database and put its name and credentials in `.env`:

```
DB_NAME=trailmates
DB_USER=postgres
DB_PASSWORD=your-password
```

Then run `python manage.py migrate` again.

### Running Celery with Redis

Without `CELERY_BROKER_URL` every task runs immediately inside the web process.
To run the tasks in the background, start Redis, set `CELERY_BROKER_URL=redis://localhost:6379/0`
and start a worker (with the scheduler) in a second terminal:

```bash
celery -A trailmates worker --beat --loglevel=info                 # Linux / macOS
celery -A trailmates worker --pool=solo --loglevel=info            # Windows (worker)
celery -A trailmates beat --loglevel=info                          # Windows (scheduler)
```

| Task                               | When it runs                                |
|------------------------------------|---------------------------------------------|
| `accounts.tasks.send_welcome_email`| after a successful registration             |
| `hikes.tasks.notify_organizer`     | when somebody joins a hike                  |
| `hikes.tasks.send_hike_reminders`  | every day at 18:00 (Celery beat)            |

## REST API

| Method                 | URL                  | Who                | What                         |
|------------------------|----------------------|--------------------|------------------------------|
| `GET`                  | `/api/trails/`       | everyone           | list of trails (paginated)   |
| `POST`                 | `/api/trails/`       | logged-in users    | add a trail                  |
| `GET`                  | `/api/trails/<id>/`  | everyone           | one trail                    |
| `PUT`, `PATCH`, `DELETE` | `/api/trails/<id>/` | the owner only    | change or delete the trail   |
| `GET`                  | `/api/hikes/`        | everyone           | upcoming hikes               |

Example body for `POST /api/trails/`:

```json
{
    "name": "Boyana Waterfall",
    "description": "A steep but short climb to the waterfall.",
    "length_km": "6.5",
    "elevation_gain_m": 400,
    "difficulty": "moderate",
    "region": "Vitosha",
    "tags": ["waterfall", "forest"]
}
```

## Tests

```bash
python manage.py test
```

## Security

- All forms use CSRF tokens; logout, join and leave work only with `POST`.
- The database is accessed only through the Django ORM (no raw SQL).
- Templates escape all user input automatically (no `|safe` on user content).
- Owners are checked on the server for every edit and delete; the profile edit and delete
  pages have no id in the URL, so another user's profile cannot be targeted.
- Secrets are read from environment variables; `.env` is not committed.
- Uploaded images are limited to 2 MB.
- With `USE_HTTPS=True` (the deployed site) cookies are sent only over HTTPS, HTTP requests
  are redirected to HTTPS and HSTS is enabled.

## Deployment

The project is prepared for [Render](https://render.com). The included
[`render.yaml`](render.yaml) Blueprint creates everything that is needed:

- a **web service** (gunicorn + WhiteNoise) with a Celery worker and the beat scheduler
  running next to it;
- a **PostgreSQL** database;
- a **Redis** (Key Value) instance used as the Celery broker.

Steps:

1. Push the project to GitHub.
2. In the Render dashboard choose **New → Blueprint** and select the repository.
3. Enter a value for `DJANGO_SUPERUSER_PASSWORD` when asked – this is the password of the
   first administrator (username `trailadmin`).
4. Click **Apply** and wait for the first deploy to finish.
5. Open `/admin/`, log in as `trailadmin` and add users to the `Moderators` and
   `Content Editors` groups.

The Blueprint sets all environment variables: `DEBUG=False`, `USE_HTTPS=True`, a generated
`SECRET_KEY`, the `DB_*` variables and `CELERY_BROKER_URL`. The host name of the site is
read from `RENDER_EXTERNAL_HOSTNAME`, which Render provides automatically.

On another platform (Railway, Heroku...) use the [`Procfile`](Procfile) and set the same
variables by hand, together with `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.

Notes:

- Static files are served by WhiteNoise.
- Uploaded files are stored in the `media/` folder. On a plan without a persistent disk
  they are lost on every redeploy.
- Emails are printed in the service logs (console backend). Set `EMAIL_BACKEND` to use a
  real mail server.
- The custom 404 / 403 / 500 pages are shown only when `DEBUG=False`.
