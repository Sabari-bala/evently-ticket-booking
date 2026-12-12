# Event Ticket Booking System

A full-stack event booking application built using Django REST Framework, React and SQLite.

## Technology Stack

**Backend:** Python 3.13, Django 5.2, Django REST Framework, Simple JWT, SQLite.

**Frontend:** React 19, Vite, React Router, TanStack Query, Axios, Tailwind CSS and Lucide React.

**Testing:** pytest, pytest-cov and Oxlint.

## Features

### Authentication
- User registration and login.
- JWT authentication.
- Role-based access for customers and administrators.

### Events
- Browse upcoming events.
- Search by event name and venue.
- Filter by category, date and ticket price.
- Admin event creation, editing and deletion.
- Add seats to existing events.

### Booking
- Book one or multiple tickets.
- Validate ticket quantities and available inventory.
- Calculate and store booking totals.
- Prevent bookings for past events.
- Cancel eligible bookings.
- Restore inventory after cancellation.
- View personal booking history.

## Architecture

The React frontend communicates with the Django REST API using Axios.

Django REST Framework handles authentication, permissions, request validation and API responses. Business operations are separated into service-layer logic. SQLite stores user, event and booking data.

## Project Structure

- `backend/src/apps/accounts/` - User authentication and account management.
- `backend/src/apps/events/` - Events, bookings and business logic.
- `backend/src/config/` - Django configuration.
- `backend/tests/` - Backend automated tests.
- `frontend/src/pages/` - Application pages.
- `frontend/src/context/` - Authentication context.
- `frontend/src/services/` - API communication.
- `.github/workflows/ci.yml` - GitHub Actions workflow.
- `prompts/` - AI-use disclosure and any assessment-required conversation exports.

## Setup

### Requirements
- Python 3.13
- Node.js 22
- npm
- Git

### Backend

From the project root:

1. Enter `backend`.
2. Create a virtual environment using `python -m venv .venv`.
3. Activate it using `.\.venv\Scripts\Activate.ps1`.
4. Install dependencies using `pip install -r requirements.txt`.
5. Return to the root and copy `.env.example` to `.env`.
6. Replace `DJANGO_SECRET_KEY` with a newly generated secret key. Keep `DJANGO_DEBUG=True` only for local development.
7. Enter `backend\src`.
8. Run `python manage.py migrate`.
9. Run `python seed_dev.py` to create the local demo accounts and sample event.
10. Run `python manage.py runserver`.

Backend URL: http://127.0.0.1:8000/

The seed command is idempotent: it does not delete existing users, bookings or events, and it does not reset existing demo-user passwords.

**Local development demo accounts only:**

| Role | Email | Password |
|---|---|---|
| Admin | `admin@evently.local` | `Evently@2026#Admin` |
| Customer | `customer@evently.local` | `Evently@2026#User` |

Do not use these demo credentials outside local development. For a separate administrator account, use `python manage.py createsuperuser` from `backend\src`.

### Frontend

Open another terminal, enter `frontend`, and run:

- `npm install`
- `npm run dev`

Frontend URL: http://localhost:5173/

## API Endpoints

All endpoints use the `/api/` prefix.

### Authentication

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/refresh` | Refresh JWT |

### Events

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/events` | List events |
| GET | `/api/events/search` | Search and filter |
| POST | `/api/events` | Create event (admin) |
| GET | `/api/events/<id>` | Retrieve event |
| PUT | `/api/events/<id>` | Update event (admin) |
| DELETE | `/api/events/<id>` | Delete event (admin) |
| POST | `/api/events/<id>/add-seats` | Add seats (admin) |
| POST | `/api/events/<id>/book` | Book tickets |

### Bookings

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/bookings/me` | View personal bookings |
| POST | `/api/bookings/<id>/cancel` | Cancel booking |

Protected endpoints require JWT authentication. Administrator operations require administrator permissions.

## Database Models

**User:** Name, email, password hash, role and account status.

**Event:** Event code, name, description, venue, category, start date, ticket price, total seats and available seats.

**Booking:** User, event, ticket quantity, total price, booking date and status.

Database constraints enforce important data integrity rules.

## Testing

### Backend

Run from `backend`:

`python -m pytest --cov=src/apps --cov-report=term-missing`

Latest recorded local result:
- 82 tests passed.
- 478 statements.
- 0 missed statements.
- 100% backend coverage.

### Frontend

Run `npm run lint` to check code quality.

Run `npm run build` to create the production build.

Latest recorded local result:
- Lint: 0 warnings and 0 errors.
- Production build: successful.

## Continuous Integration

GitHub Actions is configured in `.github/workflows/ci.yml`.

It runs backend tests, frontend linting and the frontend production build on pushes and pull requests targeting main or master.

## Screenshots

### 1. Authentication
![Registration and login](screenshots/01-authentication.png)

### 2. Event listing
![Upcoming events dashboard](screenshots/02-events-dashboard.png)

### 3. Ticket booking
![Ticket booking](screenshots/03-ticket-booking.png)

### 4. My bookings
![Customer booking history](screenshots/04-my-bookings.png)

### 5. Administrator dashboard
![Administrator event management](screenshots/05-admin-dashboard.png)

## My AI Usage

AI assistance was used for technical explanations, debugging support, test design, implementation review and documentation. Suggestions were reviewed and tested as part of development.

The file `prompts/ChatGPT_AI_Usage.md` is an AI-use disclosure summary, not a verbatim conversation export. If the assessment explicitly requires complete conversation exports, include the original unedited exports separately; do not present this summary as a transcript.

## Security

- Never commit `.env` or real credentials.
- Set a unique `DJANGO_SECRET_KEY` for each environment.
- Keep `DJANGO_DEBUG=False` outside local development.
- Configure production hosts and CORS origins.
- Use HTTPS in production.
- Never expose access tokens or passwords.

## License

Specify the applicable license before public distribution.
