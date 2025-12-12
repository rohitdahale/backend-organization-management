# Organization Management Service

A multi-tenant organization management system built with FastAPI and MongoDB.

## 🏗️ Architecture Overview

This system implements a **multi-tenant architecture** using MongoDB with:
- **Master Database**: Stores organization metadata, admin credentials, and collection references
- **Dynamic Collections**: Each organization gets its own collection for isolated data storage
- **JWT Authentication**: Secure token-based authentication for admin users

## 📋 Features

- ✅ Create organizations with admin accounts
- ✅ Dynamic MongoDB collection creation per organization
- ✅ JWT-based authentication
- ✅ Organization CRUD operations
- ✅ Secure password hashing (bcrypt)
- ✅ Role-based access control

## 🚀 Setup Instructions

### Prerequisites

- Python 3.9+
- MongoDB 4.4+ (running locally or remote)
- pip

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/rohitdahale/backend-organization-management
cd org-management-service
```

2. **Create virtual environment**
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
- The `.env` file is already created with default settings
- Update MongoDB URL if needed

5. **Start MongoDB** (if not running)
```bash
# Windows (if installed as service):
net start MongoDB

# Or download MongoDB Community Edition from:
# https://www.mongodb.com/try/download/community
```

6. **Run the application**
```bash
python run.py
```

The API will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## 📚 API Endpoints

### 1. Create Organization
```http
POST /api/v1/org/create
Content-Type: application/json

{
  "organization_name": "Acme Corp",
  "email": "admin@acme.com",
  "password": "SecurePass123"
}
```

### 2. Get Organization
```http
GET /api/v1/org/get?organization_name=Acme Corp
```

### 3. Update Organization
```http
PUT /api/v1/org/update?old_organization_name=Acme Corp
Content-Type: application/json

{
  "organization_name": "Acme Corporation",
  "email": "newadmin@acme.com",
  "password": "NewSecurePass123"
}
```

### 4. Delete Organization
```http
DELETE /api/v1/org/delete?organization_name=Acme Corp
Authorization: Bearer <jwt_token>
```

### 5. Admin Login
```http
POST /api/v1/admin/login
Content-Type: application/json

{
  "email": "admin@acme.com",
  "password": "SecurePass123"
}
```

## 🏛️ Project Structure
```
org-management-service/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py           # API endpoints
│   │   └── dependencies.py     # Auth dependencies
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration settings
│   │   └── database.py         # Database connections
│   ├── models/
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── organization.py     # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   └── organization_service.py  # Business logic
│   └── utils/
│       ├── __init__.py
│       └── security.py         # Security utilities
├── .env                        # Environment variables
├── requirements.txt
├── run.py
└── README.md
```

## 🔒 Security Features

- **Password Hashing**: Bcrypt with automatic salt generation
- **JWT Tokens**: Signed tokens with expiration
- **Role-Based Access**: Only organization admins can delete their organizations
- **Input Validation**: Pydantic models for request validation

## 🎯 Design Decisions & Trade-offs

### Architecture Choice: Multi-Tenant with Dynamic Collections

**Pros:**
- ✅ Data isolation per organization
- ✅ Easy to scale individual organizations
- ✅ Simpler than managing separate databases
- ✅ Better resource utilization

**Cons:**
- ❌ Collection proliferation with many organizations
- ❌ Harder to implement cross-organization queries
- ❌ MongoDB collection limits (though rarely hit)

### Alternative: Database-per-Tenant
For better isolation and scalability, consider:
- Separate MongoDB database per organization
- Better security and compliance
- Easier backups and migrations
- Higher infrastructure cost

## 📝 Testing the API

Visit `http://localhost:8000/docs` for interactive API documentation.

## 📊 Architecture Diagram

See `ARCHITECTURE.md` for detailed system architecture.

## 👥 Author

Backend Intern Assignment Submission
