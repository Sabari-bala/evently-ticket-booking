# Evently — Event ticket booking system

Evently is a full-stack event ticket booking application built with
Django REST Framework and React. Users can discover events, book
tickets, manage bookings, and view their booking history.
Administrators can manage events and ticket inventory.

## Features

### User accounts
- Register and sign in with email and password.
- Authenticate API requests with JSON Web Tokens (JWT).
- Enforce customer and administrator permissions.

### Event discovery and management
- Browse upcoming events and view event details.
- Search by event name and venue.
- Filter by category, date range, and ticket price.
- Create, update, and delete events as an administrator.
- Add seats to an existing event.
- Validate event codes, dates, prices, and seat capacity.

### Ticket booking
- Book one or more tickets for an event.
- Check availability and calculate the booking total.
- Prevent bookings after an event has started or when seats are
  unavailable.
- View personal booking history.
- Cancel eligible bookings and return seats to inventory.

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python 3.13, Django 5.2, Django REST Framework |
| Authentication | Simple JWT |
| Database | SQLite |
| Frontend | React 19, Vite, React Router |
| Data and API | TanStack Query, Axios |
| Styling and icons | Tailwind CSS, Lucide React |
| Backend tests | pytest, pytest-django, pytest-cov |
| Frontend checks | Oxlint, Vite production build |
| CI | GitHub Actions |

## Architecture

The React application communicates with the Django REST API over
HTTP. Axios handles API requests, while TanStack Query manages
server state and cache updates.

The backend separates responsibilities across:
- **Models:** users, events, bookings, and database constraints.
- **Serializers:** request validation and response representation.
- **Views and permissions:** HTTP endpoints and role-based access.
- **Services:** event management, booking, cancellation, and
  inventory operations.

Booking and cancellation operations use database transactions
to keep ticket inventory and booking records consistent.

## Project structure

```text
.
├── .github/workflows/ci.yml
├── backend/
│   ├── src/
│   │   ├── apps/
│   │   │   ├── accounts/
│   │   │   └── events/
│   │   ├── config/
│   │   └── seed_dev.py
│   ├── tests/
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   ├── package.json
│   └── package-lock.json
├── prompts/
│   └── AI_Usage.md
├── screenshots/
└── .env.example
```

## Getting started

### Prerequisites

- Python 3.13
- Node.js 22 or later
- npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Sabari-bala/evently-ticket-booking.git
cd evently-ticket-booking
```

### 2. Configure environment variables

Create a `.env` file in the repository root using
`.env.example` as the template.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Set `DJANGO_SECRET_KEY` to a newly generated secret. Generate one
with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Keep `DJANGO_DEBUG=True` only for local development. Do not commit
the `.env` file.

### 3. Set up and run the backend

From the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd src
python manage.py migrate
python seed_dev.py
python manage.py runserver
```

For macOS / Linux, activate the virtual environment with
`source .venv/bin/activate` instead.

The API is available at
[`http://127.0.0.1:8000/`](http://127.0.0.1:8000/).

The project uses SQLite for local development. Django creates the
database under `backend/db/` when required.

### 4. Set up and run the frontend

Open a second terminal from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

The frontend is available at
[`http://localhost:5173/`](http://localhost:5173/).

## Local demo accounts

The seed script creates a sample event and these local development
accounts:

| Role | Email | Password |
|---|---|---|
| Administrator | `admin@evently.local` | `Evently@2026#Admin` |
| Customer | `customer@evently.local` | `Evently@2026#User` |

The seed script is idempotent. It does not delete existing users,
bookings, or events, and it does not reset existing demo-user
passwords.

> [!WARNING]
> These credentials are for local development only. Never use them
> in a deployed environment. Create a separate administrator with
> `python manage.py createsuperuser` when needed.

## API overview

All application API routes use the `/api/` prefix.

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Obtain JWT tokens |
| POST | `/api/auth/refresh` | Refresh an access token |

### Events

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/events` | Authenticated users |
| GET | `/api/events/<id>` | Public |
| GET | `/api/events/search` | Authenticated users |
| POST | `/api/events` | Administrator |
| PUT | `/api/events/<id>` | Administrator |
| DELETE | `/api/events/<id>` | Administrator |
| POST | `/api/events/<id>/add-seats` | Administrator |
| POST | `/api/events/<id>/book` | Authenticated users |

### Bookings

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/bookings/me` | Authenticated user |
| POST | `/api/bookings/<id>/cancel` | Booking owner |

Protected endpoints require a JWT access token. Administrator
operations require an administrator account.

## Data model

- **User:** name, email, password hash, role, and account status.
- **Event:** event code, title, description, venue, category,
  start time, ticket price, and seat inventory.
- **Booking:** user, event, ticket quantity, total price, booking
  timestamp, and status.

Database constraints protect important invariants, including
positive ticket quantities and prices, unique event codes, and
available seats not exceeding total seats.

## Testing

Run backend tests from the `backend/` directory:

```bash
python -m pytest --cov=src/apps --cov-report=term-missing
```

Run frontend checks from the `frontend/` directory:

```bash
npm ci
npm run lint
npm run build
```

### Latest verified CI results

The latest successful GitHub Actions run on `main`
([run #49143495673](https://github.com/Sabari-bala/evently-ticket-booking/actions/runs/49143495673))
reported:

| Check | Result |
|---|---:|
| Backend tests | 97 passed |
| Backend application coverage | 100% (508 statements, 0 missed) |
| Frontend lint | 0 warnings, 0 errors |
| Frontend production build | Passed |

These figures describe that specific CI run and may change as
the project evolves.

## Continuous integration

GitHub Actions runs the backend test suite with coverage, frontend
linting, and the frontend production build for pushes and pull
requests targeting `main` or `master`.

Workflow: [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Screenshots

| Screen | Preview |
|---|---|
| Authentication | ![Evently registration and login](screenshots/01-authentication.png) |
| Event discovery | ![Evently event listing](screenshots/02-events-dashboard.png) |
| Ticket booking | ![Evently ticket booking](screenshots/03-ticket-booking.png) |
| Booking history | ![Evently customer bookings](screenshots/04-my-bookings.png) |
| Administrator dashboard | ![Evently administrator dashboard](screenshots/05-admin-dashboard.png) |

## AI-assisted development

ChatGPT and DeepSeek supported different stages of this project. I
used them for technical explanations, planning, debugging, test
design, implementation review, and documentation. I reviewed
suggestions, made implementation decisions, integrated changes, and
verified the application through tests and CI.

The development record in [`prompts/AI_Usage.md`](prompts/AI_Usage.md)
summarizes how each tool was used. It is a disclosure summary, not a
prompt archive or verbatim conversation transcript. No conversation
threads or full chat exports are included.

## Security notes

- Keep `.env` and all real credentials out of version control.
- Use a unique, securely generated `DJANGO_SECRET_KEY` per
  environment.
- Set `DJANGO_DEBUG=False` outside local development.
- Configure `DJANGO_ALLOWED_HOSTS` and
  `CORS_ALLOWED_ORIGINS` for the deployment environment.
- Serve production traffic over HTTPS.
- Never expose passwords, secret keys, or JWTs in logs or source
  control.
