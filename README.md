# PulseNotify

PulseNotify is a Django REST API that allows users to create flight price alerts and receive notifications when flight prices drop below a configured threshold. The project uses PostgreSQL for data storage, Redis as the message broker, and Celery for background task processing.

---

## Tech Stack

* Python 3
* Django
* Django REST Framework
* PostgreSQL
* Redis
* Celery
* Celery Beat
* Docker Compose
* JWT Authentication

---

## Project Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd PulseNotify
```

---

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure environment variables

Create a `.env` file in the project root.

Example:

```env
SECRET_KEY=django-secret-key

DEBUG=True

DB_NAME=pulsenotify
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5433

DJANGO_SETTINGS_MODULE=pulsenotify.settings.local
```

---

## Running PostgreSQL & Redis

Start PostgreSQL and Redis using Docker Compose.

```bash
docker compose up -d
```

Verify the containers are running:

```bash
docker ps
```

---

## Create Database

If the database does not already exist:

```bash
docker exec -it <postgres-container-name> psql -U postgres
```

Inside PostgreSQL:

```sql
CREATE DATABASE pulsenotify;
```

Exit:

```sql
\q
```

---

## Apply Migrations

```bash
python manage.py makemigrations

python manage.py migrate
```

---

## Run the Django Development Server

Open a terminal:

```bash
python manage.py runserver
```

The API will be available at:

```
http://127.0.0.1:8000/
```

---

# Running Celery

Open **three separate terminals**.

---

## Terminal 1 — Django Server

```bash
python manage.py runserver
```

---

## Terminal 2 — Celery Worker

Windows:

```bash
celery -A pulsenotify worker --pool=solo --loglevel=info
```

Linux/macOS:

```bash
celery -A pulsenotify worker --loglevel=info
```

---

## Terminal 3 — Celery Beat

```bash
celery -A pulsenotify beat --loglevel=info
```

Celery Beat periodically schedules background jobs, while the Celery Worker executes them.

---

## Run Tests

```bash
python manage.py test
```

---

## API Endpoints

| Method | Endpoint                            | Description                            |
| ------ | ----------------------------------- | -------------------------------------- |
| POST   | `/api/auth/register/`               | Register a new user                    |
| POST   | `/api/auth/login/`                  | Login and receive JWT token            |
| POST   | `/api/alerts/`                      | Create a flight price alert            |
| GET    | `/api/alerts/`                      | List alerts for the authenticated user |
| DELETE | `/api/alerts/<id>/`                 | Deactivate an alert                    |
| GET    | `/api/flights/price/?route=DEL-BOM` | Get a mock flight price                |
| GET    | `/api/admin/summary/`               | Admin dashboard statistics             |

---

## Authentication

Protected endpoints require a JWT access token.

Example header:

```http
Authorization: Bearer <your_access_token>
```

---

## Project Structure

```
PulseNotify/
│
├── pulse/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── permissions.py
│   ├── tasks.py
│   ├── signals.py
│   └── tests.py
│
├── pulsenotify/
│   ├── settings/
│   │   ├── base.py
│   │   ├── local.py
│   │   └── production.py
│   ├── celery.py
│   └── urls.py
│
├── docker-compose.yml
├── manage.py
├── requirements.txt
└── README.md
```

---

## Background Processing

* **Redis** acts as the message broker.
* **Celery Worker** executes background tasks.
* **Celery Beat** periodically schedules the `check_prices` task.
* When a flight price is less than or equal to a user's threshold, a notification is recorded in the `NotificationLog`.

---

## Notes

* PostgreSQL runs on port **5433**.
* Redis runs on port **6379**.
* On Windows, Celery should be started using the `--pool=solo` option.
* Ensure PostgreSQL, Redis, the Django server, Celery Worker, and Celery Beat are all running before testing background jobs.
