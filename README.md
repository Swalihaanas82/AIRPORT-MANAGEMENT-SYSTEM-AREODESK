# AeroDesk — Airport Management System

A full-stack academic web application for managing airport flight schedules and passenger records.

## Frontend
- HTML templates (`templates/index.html`)
- Responsive CSS (`static/style.css`)
- JavaScript dashboard and API integration (`static/script.js`)
- Public flight search and status display
- Administrator login and management dashboard

## Backend
- Python 3.9+ and Flask (`app.py`, `routes.py`)
- Session-based administrator authentication (`auth.py`)
- MySQL database access (`database.py`)
- Automatic flight/passenger status calculation (`status.py`)
- JSON API endpoints for flight and passenger CRUD operations

## Main features
1. View and search flights without logging in.
2. Administrator login and logout.
3. Add, edit, list and delete flights.
4. Add, edit, list and delete passengers.
5. Automatically update flight status:
   - More than 30 minutes before departure: Scheduled
   - Within 30 minutes before departure: Departing Soon
   - Between departure and arrival: In Air
   - At or after arrival: Arrived
6. Automatically update passenger status:
   - More than 2 hours before departure: Not Checked-in
   - Within 2 hours before departure: Checked-in
   - At or after departure: Boarded

## Requirements
- Python 3.9+
- MySQL Server 8+
- A modern web browser

## Setup (Windows)
1. Extract this ZIP and open the `Airport-Management-System` folder in VS Code.
2. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\\Scripts\\activate
   ```
3. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
4. Create the database and tables by running `schema.sql` in MySQL Workbench, or:
   ```powershell
   mysql -u root -p < schema.sql
   ```
5. Copy `.env.example` to `.env` and edit the database credentials, administrator username/password and secret key.
6. Start the server:
   ```powershell
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

## Setup (macOS/Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mysql -u root -p < schema.sql
cp .env.example .env
# Edit .env, then:
python app.py
```

## Administrator credentials
The sample `.env.example` values are for local demonstration only. Change `ADMIN_USERNAME`, `ADMIN_PASSWORD`, and `SECRET_KEY` in your local `.env` before using the application. Do not commit `.env` or share real passwords.

## API overview
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/flights?q=` | Public flight list/search |
| POST | `/api/login` | Administrator login |
| POST | `/api/logout` | Administrator logout |
| GET | `/api/session` | Check login state |
| POST | `/api/flights` | Add flight (admin) |
| PUT | `/api/flights/<id>` | Update flight (admin) |
| DELETE | `/api/flights/<id>` | Delete flight (admin) |
| GET/POST | `/api/passengers` | List/add passengers (admin) |
| PUT | `/api/passengers/<id>` | Update passenger (admin) |
| DELETE | `/api/passengers/<id>` | Delete passenger (admin) |

## Project structure
```text
Airport-Management-System/
├── app.py
├── auth.py
├── database.py
├── routes.py
├── status.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

This project is intended as a local academic demonstration. It is not configured for production deployment.
