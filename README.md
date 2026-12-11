# HorizonTechX Job Board Platform

A Job Board Platform developed using Python, Django and Django REST Framework as part of the Horizon TechX Back-end Development Internship.

The application connects employers and candidates through REST APIs, allowing employers to publish job vacancies and candidates to explore opportunities and apply for jobs.

## Features

- Employer registration and authentication
- Candidate registration and authentication
- Token-based authentication
- Job posting and management
- Job searching and filtering
- Resume upload and management
- Job application submission
- Application status tracking
- Employer and candidate notifications
- Employer recruitment reports
- Django Admin dashboard
- Homepage with central navigation

## Technologies Used

- Python 3.14
- Django 6.1.4
- Django REST Framework 3.18.3
- SQLite
- HTML
- CSS
- REST APIs
- Token Authentication

## Project Structure

```text
JobBoard/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── jobboard/
│   ├── settings.py
│   ├── urls.py
│   ├── views.py
│   ├── wsgi.py
│   └── templates/
│       └── home.html
└── jobs/
    ├── models.py
    ├── serializers.py
    ├── permissions.py
    ├── notifications.py
    ├── views.py
    ├── urls.py
    ├── admin.py
    └── migrations/
        └── 0001_initial.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shubhampagare06/HorizonTechX_JobBoard.git
cd HorizonTechX_JobBoard
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/employer/` | Employer registration |
| POST | `/api/auth/register/candidate/` | Candidate registration |
| POST | `/api/auth/login/` | User login |
| GET | `/api/jobs/` | Browse and search jobs |
| POST | `/api/jobs/` | Post a job |
| GET | `/api/jobs/mine/` | View employer's jobs |
| POST | `/api/jobs/{id}/apply/` | Apply for a job |
| GET/POST | `/api/resumes/` | View and upload resumes |
| GET | `/api/applications/` | Track applications |
| PATCH | `/api/applications/{id}/status/` | Update application status |
| GET | `/api/notifications/` | View notifications |
| GET | `/api/reports/employer/` | Employer reports |

## Authentication

Protected endpoints use Token Authentication.

Include the following header in authenticated requests:

```text
Authorization: Token YOUR_AUTH_TOKEN
```

## Admin Dashboard

http://127.0.0.1:8000/admin/

## Developer

Developed as part of the Horizon TechX Back-end Development Internship.

**Project Repository:**  
https://github.com/shubhampagare06/HorizonTechX_JobBoard
