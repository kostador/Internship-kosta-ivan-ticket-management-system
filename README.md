# Internship-kosta-ivan-ticket-management-system
Academy Assignment: Custom Ticket Management Backend 

**Project Overview**

A backend application for managing tickets and sprints, developed using Django, Django REST Framework and PostgreSQL.

The system supports two user roles:

- **Admin** - manages tickets and sprints.
- **Employee** - views tickets and sprint information according to their ticket assignments.

**Technologies Used**
- Python
- Django
- Django REST Framework
- PostgreSQL
- Token Authentication
- drf-spectacular (Swagger UI)
- django-filter

**1.Installation Instructions**

Clone the repository:

```bash
git clone https://github.com/kostador/Internship-kosta-ivan-ticket-management-system.git
cd Internship-kosta-ivan-ticket-management-system
```
**Create a virtual environment:**
```bash
python -m venv venv
```

**Activate it on Windows:**
```bash
venv\Scripts\activate
```

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**2.Databse Setup**

Make sure PostgreSQL is installed and running.

Create a PostgreSQL database and user.

Create a '.env' file in the project root directory:

```dotenv
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432

USE_HTTPS=False
CSRF_TRUSTED_ORIGINS=
```

Replace the placeholder values with your local database credentials.

**Important**: Never upload your actual .env file to GitHub.

**3.Migration Instructions**

Apply database migrations:
```bash
python manage.py migrate
```

Check migration status:
```bash
python manage.py showmigrations
```

**4.Test Execution**

Run the automated test suite:
```bash
python manage.py test
```

**5.Application Startup**

Start the development server:
```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

**Django admin**

http://127.0.0.1:8000/admin/

**API Documentation**

Swagger UI:

http://127.0.0.1:8000/api/docs/
