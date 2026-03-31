# Family Meeting Manager

A mobile-friendly web application for couples to manage recurring family meetings, agendas, to-dos, and shared tasks.

## Features

- **Recurring Meetings**: Schedule weekly, monthly, quarterly meetings with different categories (finances, life planning, schedules, etc.)
- **Agenda Items**: Add items to meetings in advance, categorize by discuss/decide/inform/prepare, set priorities
- **To-Do Tracking**: Create standalone or meeting-linked to-dos, assign, and track completion
- **Shared Shopping List**: Collaborative shopping with categories and purchase tracking
- **SMS Integration**: Text agenda items and to-dos directly to the app (Twilio webhook)
- **Mobile-First UI**: Responsive design optimized for smartphones
- **Simple 2-User Auth**: Built for couples with simple token-based authentication

## Tech Stack

- **Backend**: Python + FastAPI + SQLAlchemy
- **Database**: SQLite (zero-config, portable)
- **Frontend**: Jinja2 templates + HTMX (no build step, mobile-optimized CSS)
- **Auth**: Simple token-based (2 users only)

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Seed the database with initial users

```bash
python3 seed.py
```

This creates:
- **Alex** with token (shown in output)
- **Jordan** with token (shown in output)
- 4 meeting types (Weekly Sync, Monthly Finances, etc.)
- 2 sample meetings

### 3. Run the application

```bash
python3 run.py
```

The app will start at `http://localhost:8000`

### 4. Login

Visit the login page and select "Login as Alex" or "Login as Jordan" (or enter your name).

## Project Structure

```
app/
├── main.py                  # FastAPI app entry point
├── config.py               # Settings and configuration
├── database.py             # SQLAlchemy setup
├── auth.py                 # Token-based authentication
├── models.py               # Database models
├── routers/                # API endpoints
│   ├── auth.py             # Login/logout
│   ├── dashboard.py        # Home dashboard
│   ├── meetings.py         # Meeting CRUD
│   ├── agenda.py           # Agenda item management
│   ├── todos.py            # To-do management
│   ├── shopping.py         # Shopping list
│   └── sms.py              # Twilio SMS webhook
├── services/               # Business logic
│   ├── sms_parser.py       # Parse SMS commands
│   └── meeting_prep.py     # Generate meeting prep summaries
└── templates/              # Jinja2 HTML templates
    ├── base.html           # Base layout
    ├── login.html          # Login page
    ├── dashboard.html      # Home dashboard
    ├── meetings/           # Meeting pages
    ├── todos/              # To-do pages
    └── shopping/           # Shopping list pages
```

## API Endpoints

### Authentication
- `POST /login` - Login by name
- `GET /logout` - Logout

### Dashboard
- `GET /` - Home dashboard with quick summary

### Meetings
- `GET /meetings` - List all meetings
- `GET /meetings/{id}` - View meeting details
- `POST /meetings` - Create a new meeting
- `PATCH /meetings/{id}` - Update meeting status/notes

### Agenda Items
- `POST /agenda/{meeting_id}` - Add item to meeting
- `PATCH /agenda/{item_id}` - Mark item resolved
- `DELETE /agenda/{item_id}` - Delete agenda item

### To-Dos
- `GET /todos` - List all to-dos
- `POST /todos` - Create a new to-do
- `PATCH /todos/{id}` - Update to-do status
- `DELETE /todos/{id}` - Delete to-do

### Shopping List
- `GET /shopping` - View shopping list
- `POST /shopping` - Add item
- `PATCH /shopping/{id}` - Mark purchased/unpurchased
- `DELETE /shopping/{id}` - Remove item

### SMS Webhook
- `POST /sms/webhook` - Twilio webhook endpoint

## SMS Commands

Text your family meeting number:

- `Buy milk` - Add to next meeting agenda
- `agenda: Discuss budget` - Explicitly add agenda item
- `todo: Call plumber` - Create a to-do

## Database Schema

### Users
- id, name, phone, token, created_at

### Meeting Types
- id, name, category, frequency, day_of_week, day_of_month, template_items

### Meetings
- id, meeting_type_id, title, scheduled_at, duration_min, status, notes

### Agenda Items
- id, meeting_id, added_by, title, description, category, priority, source, is_resolved, resolution

### To-Dos
- id, title, description, assigned_to, meeting_id, due_date, status, priority, created_by

### Shopping Items
- id, item, quantity, category, added_by, is_purchased, purchased_by

### Calendar Events
- id, title, description, event_date, recurrence, category, created_by

## Deployment

The app is a single Python process with SQLite database, making it trivial to deploy:

1. Copy the entire `glowing-broccoli` folder to your server
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python3 run.py` (or use a process manager like systemd or supervisor)
4. Optionally put behind a reverse proxy (nginx) for HTTPS

The `family.db` file will be auto-created on first run.

## Future Enhancements

- Calendar view
- Meeting minutes/notes editor with markdown
- Recurring to-do generation
- Email notifications before meetings
- Mobile app (Kivy/Flutter)
- Multi-family support with role-based access
- Meeting templates with auto-generated agendas
- Integration with Google Calendar

## License

MIT
