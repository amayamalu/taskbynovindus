# Task Management Django Project

## Setup

1. Create and activate a virtualenv (python -m venv venv; source venv/bin/activate)
2. Install requirements: pip install -r requirements.txt
3. Run migrations: python manage.py migrate
4. Create a superuser: python manage.py createsuperuser
5. Start the server: python manage.py runserver

## API Endpoints

- POST /api/token/  -> obtain JWT (username & password)
- POST /api/token/refresh/ -> refresh token
- GET /api/tasks/ -> tasks assigned to logged-in user
- PUT /api/tasks/<id>/ -> update task (to mark completed include status, completion_report, worked_hours)
- GET /api/tasks/<id>/report/ -> Admins/SuperAdmins can view report for completed tasks

Admin Panel pages at /admin-panel/ (login required)
