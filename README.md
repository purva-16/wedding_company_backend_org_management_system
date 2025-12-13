# Organization Management Service

**Full-Stack Multi-Tenant Application with Integrated Frontend**  
*Backend Internship Assignment – Wedding Company Project*

---

## Project Overview

This project is a **complete full-stack, multi-tenant organization management system** built using a Django backend with an integrated frontend interface. It enables multiple organizations to operate within the same application while ensuring **strict data isolation** through dynamically created MongoDB collections.

---

## Provided Documents
- [Main Document](./MainDocument.pdf)
- [Design Choices Document](./DesignChoices.pdf)

---

### Key Features

* **Full-Stack Application**: Fully integrated frontend served directly by Django
* **Multi-Tenancy**: Each organization operates on its own isolated MongoDB collection
* **JWT Authentication**: Secure token-based authentication for protected operations
* **Dynamic Collection Management**: MongoDB collections are created and managed programmatically
* **RESTful API Design**: Clean and intuitive REST endpoints
* **Class-Based Architecture**: Modular structure with clear separation of concerns
* **Interactive Web Interface**: Frontend supports all system operations
* **Real-Time Connection Status**: Frontend displays backend health status

---

## Tech Stack

* **Backend Framework**: Django 4.2.7 with Django REST Framework
* **Database**: MongoDB 6.0+ using Djongo ORM adapter
* **Authentication**: JWT (python-jose) with bcrypt password hashing
* **Frontend**: Integrated HTML, CSS, and JavaScript interface
* **CORS Management**: django-cors-headers
* **API Structure**: REST endpoints under the `/api/` prefix

---

## System Architecture

The system follows a layered architecture with an integrated frontend:

```
Web Browser
        ↓
Frontend Interface (HTML/JS) - Served by Django at "/"
        ↓
API Layer (Views) - RESTful endpoints at "/api/"
        ↓
Middleware (JWT Authentication)
        ↓
Service Layer (Business Logic)
        ↓
Repository Layer (Data Access)
        ↓
Database Layer (MongoDB)
```

---

## Project Structure

```bash
org_management/
├── config/
│   ├── settings.py          # Django configuration with CORS
│   ├── urls.py              # Main URL routing (frontend + API)
│   └── views.py             # Frontend view
│
├── apps/
│   ├── core/
│   │   ├── database.py      # MongoDB connection singleton
│   │   └── security.py      # JWT & password hashing
│   │
│   ├── organizations/
│   │   ├── models.py        # Organization & AdminUser models
│   │   ├── repositories.py  # Database operations
│   │   ├── services.py      # Business logic
│   │   ├── serializers.py   # Request/Response validation
│   │   ├── views.py         # API endpoints
│   │   └── urls.py          # API URL routing
│   │
│   └── authentication/
│       ├── services.py      # Authentication logic
│       ├── middleware.py    # JWT validation
│       ├── views.py         # Login endpoint
│       └── urls.py          # Authentication routing
│
├── frontend/
│   └── index.html           # Complete web interface
│
├── .env                     # Environment variables
├── requirements.txt         # Python dependencies
└── manage.py                # Django management script
```

---

## Installation Instructions

### Prerequisites

* Python 3.10 or later
* MongoDB 6.0 or later
* pip (Python package manager)
* Modern web browser (Chrome, Firefox, Safari, Edge)

---

### Step 1: Install MongoDB

**Windows**

```bash
# Download from https://www.mongodb.com/try/download/community
# Install as a Windows Service
mongod --version
net start MongoDB
```

**macOS**

```bash
brew tap mongodb/brew
brew install mongodb-community@7.0
brew services start mongodb-community@7.0
```

**Linux (Ubuntu/Debian)**

```bash
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
sudo systemctl enable mongod
```

---

### Step 2: Project Setup

```bash
git clone <repository-url>
cd org_management

python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

---

### Step 3: Environment Configuration

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_NAME=master_db

JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRY_MINUTES=30
```

---

### Step 4: Run the Application

```bash
python manage.py migrate
python manage.py runserver
```

The application will be accessible at:

👉 [http://localhost:8000/](http://localhost:8000/)

---

## Using the Application

### Accessing the Full-Stack Interface

1. Open a web browser
2. Navigate to `http://localhost:8000/`
3. The Organization Management interface will load
4. Confirm the presence of the **🟢 Connected to Backend** status indicator

---

### Application Capabilities

The integrated frontend provides complete access to all system features.

#### Create Organization

* Navigate to the **Create Organization** tab
* Enter organization name, admin email, and password
* Password must include at least 8 characters with uppercase, lowercase, and numeric characters
* Submit the form to create the organization
* A success response displays organization and admin details

#### Get Organization Details

* Navigate to the **Get Organization** tab
* Enter the organization name
* Retrieve and view organization metadata including status and timestamps

#### Admin Login

* Navigate to the **Login** tab
* Enter admin credentials
* On success, the JWT token is displayed and stored in browser localStorage

#### Update Organization

* Requires prior authentication
* Navigate to the **Update Organization** tab
* Enter the new organization name
* Data is automatically migrated to the new collection
* A confirmation message indicates successful migration

#### Delete Organization

* Requires prior authentication
* Navigate to the **Delete Organization** tab
* Enter the organization name
* Confirm deletion to permanently remove all organization data

---

## API Endpoints Reference

### Organization Management

**Base URL:** `http://localhost:8000/api/org/`

* `POST /create` – Create a new organization
* `GET /get?organization_name=<name>` – Retrieve organization details
* `PUT /update` – Update organization information (JWT required)
* `DELETE /delete` – Delete an organization (JWT required)

### Authentication

**Base URL:** `http://localhost:8000/api/admin/`

* `POST /login` – Admin authentication and JWT issuance

### System Endpoints

* `GET /` – Frontend interface
* `GET /health/` – Backend health check
* `GET /api/` – API documentation

---

## Testing the Application

### Complete User Workflow

**Scenario:** Create, authenticate, update, and delete an organization

1. Create an organization using the frontend
2. Retrieve organization details
3. Login as admin and obtain JWT token
4. Update organization name and migrate data
5. Delete the organization and confirm removal

---

### MongoDB Verification

```bash
mongosh
use master_db
show collections
db.organizations.find().pretty()
db.admin_users.find().pretty()
exit
```

---

### Frontend Features to Validate

* Backend connection status indicator
* Form-level validation and error messages
* Password strength enforcement
* Loading indicators during API calls
* Token persistence across page reloads
* Authorization enforcement for protected actions

---

## Design Patterns Used

* **Repository Pattern**: Separates persistence logic from business logic
* **Service Layer Pattern**: Encapsulates core business rules
* **Middleware Pattern**: Centralized JWT authentication handling
* **Singleton Pattern**: Efficient MongoDB connection reuse
* **Modified MVC Pattern**: JavaScript-driven frontend interactions

---

## Security Features

* bcrypt password hashing with salt
* JWT-based stateless authentication with expiration
* Configured CORS protection
* Frontend and backend input validation
* Organization-level authorization enforcement
* CSRF protection via Django
* XSS prevention through input sanitization

---

## Database Schema

### organizations Collection

```json
{
  "_id": "ObjectId",
  "organization_name": "acme_corp",
  "organization_id": "org_acme_corp_a3f2b8c1",
  "collection_name": "org_acme_corp_a3f2b8c1",
  "status": "active",
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```

### admin_users Collection

```json
{
  "_id": "ObjectId",
  "email": "admin@acme.com",
  "password_hash": "$2b$12$...",
  "organization_id": "org_acme_corp_a3f2b8c1",
  "role": "admin",
  "is_active": true,
  "created_at": "ISODate"
}
```

### Dynamic Organization Collections

```json
{
  "_id": "ObjectId",
  "_initialized": true,
  "created_at": "ISODate",
  "description": "Organization data collection"
}
```

---

## Troubleshooting

### Backend Not Running

* Ensure Django server is running
* Start server using `python manage.py runserver`
* Verify MongoDB connectivity using `mongosh`

### CORS Errors

* Confirm `django-cors-headers` is installed
* Ensure proper middleware and settings configuration

### Authentication Issues

* Re-login if token has expired
* Clear browser localStorage if needed

### Port Conflicts

```bash
python manage.py runserver 8001
```

---

## Application Architecture Highlights

* Single-port deployment for frontend and backend
* Automatic API endpoint detection by frontend
* Unified error handling across stack
* Automatic JWT storage and reuse
* Real-time UI feedback

---

## User Experience Enhancements

* Live backend connection monitoring
* Inline form validation
* Confirmation dialogs for destructive actions
* Loading and success indicators
* Responsive design for all devices

---

## Future Enhancements

* Redis-based caching
* API rate limiting
* Centralized logging and monitoring
* Horizontal scaling with database sharding
* Webhook support
* Multi-region deployment
* Analytics dashboard
* Extended user roles
* Organization-level settings

---

## Project Statistics

* Approx. 2,500 lines of code
* 15 Python modules
* 5 API endpoints
* 6 architectural layers
* 4 design patterns implemented
* 7 security mechanisms

---

## License

This project was developed as part of a backend internship assignment.

---

## Contact

For questions or issues, please reach out to the development team.
