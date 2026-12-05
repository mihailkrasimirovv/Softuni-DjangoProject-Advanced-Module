# TrailMates

A small community site for hikers, built with Django and Django REST Framework.
Visitors can browse hiking trails and planned group hikes. Registered members can add
trails, plan hikes, join other people's hikes and write reviews.

## Status

Ready so far:

- project setup, home and about pages, custom user model
- registration, login, logout, profiles and user groups
- trails with search, filters and sorting
- group hikes with joining and leaving
- trail reviews and ratings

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
| celery, redis         | asynchronous and scheduled tasks           |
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
| `DB_NAME`              | empty → SQLite                   | PostgreSQL database name; when set, PostgreSQL is used    |
| `DB_USER`              | `postgres`                       | PostgreSQL user                                           |
| `DB_PASSWORD`          | empty                            | PostgreSQL password                                       |
| `DB_HOST`              | `localhost`                      | PostgreSQL host                                           |
| `DB_PORT`              | `5432`                           | PostgreSQL port                                           |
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

## Security

- All forms use CSRF tokens; logout, join and leave work only with `POST`.
- The database is accessed only through the Django ORM (no raw SQL).
- Templates escape all user input automatically (no `|safe` on user content).
- Owners are checked on the server for every edit and delete; the profile edit and delete
  pages have no id in the URL, so another user's profile cannot be targeted.
- Secrets are read from environment variables; `.env` is not committed.
- Uploaded images are limited to 2 MB.
