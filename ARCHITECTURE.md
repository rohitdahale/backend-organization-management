# System Architecture

## High-Level Architecture Diagram
```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                            │
│          (Web Browser, Mobile App, Postman, cURL)               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP Requests (JSON)
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                      API GATEWAY LAYER                          │
│                   FastAPI Application (Port 8000)               │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                    API Endpoints                          │ │
│  │  POST   /api/v1/org/create        [Create Org]           │ │
│  │  GET    /api/v1/org/get           [Get Org Info]         │ │
│  │  PUT    /api/v1/org/update        [Update Org]           │ │
│  │  DELETE /api/v1/org/delete   🔒   [Delete Org]           │ │
│  │  POST   /api/v1/admin/login       [Admin Login]          │ │
│  └───────────────────────┬───────────────────────────────────┘ │
│                          │                                      │
│  ┌───────────────────────▼───────────────────────────────────┐ │
│  │              Authentication Middleware                    │ │
│  │  • Extract JWT Token from Authorization Header           │ │
│  │  • Validate Token Signature                              │ │
│  │  • Check Token Expiration                                │ │
│  │  • Extract User Info (email, org_id)                     │ │
│  └───────────────────────┬───────────────────────────────────┘ │
└────────────────────────┬─┴────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                     BUSINESS LOGIC LAYER                        │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │           OrganizationService (Class)                     │ │
│  │  • create_organization()                                  │ │
│  │  • get_organization()                                     │ │
│  │  • update_organization()                                  │ │
│  │  • delete_organization()                                  │ │
│  │  • authenticate_admin()                                   │ │
│  └───────────────────────┬───────────────────────────────────┘ │
│                          │                                      │
│  ┌───────────────────────▼───────────────────────────────────┐ │
│  │              SecurityUtils (Class)                        │ │
│  │  • get_password_hash()      → bcrypt                      │ │
│  │  • verify_password()        → bcrypt                      │ │
│  │  • create_access_token()    → JWT                         │ │
│  │  • decode_token()           → JWT                         │ │
│  └───────────────────────┬───────────────────────────────────┘ │
└────────────────────────┬─┴────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                      DATA LAYER                                 │
│                  MongoDB Database                               │
│                                                                 │
│  ┌────────────────────────────────────────────────────────────┐│
│  │  Database: master_organization_db                          ││
│  │                                                            ││
│  │  ┌──────────────────────────────────────────────────────┐ ││
│  │  │  Collection: organizations (MASTER)                  │ ││
│  │  │  ┌────────────────────────────────────────────────┐  │ ││
│  │  │  │ Document Schema:                               │  │ ││
│  │  │  │ {                                              │  │ ││
│  │  │  │   _id: ObjectId                                │  │ ││
│  │  │  │   organization_name: "Acme Corp"               │  │ ││
│  │  │  │   collection_name: "org_acme_corp"             │  │ ││
│  │  │  │   admin_email: "admin@acme.com"                │  │ ││
│  │  │  │   admin_password: "$2b$12$hashed..."           │  │ ││
│  │  │  │   created_at: ISODate(...)                     │  │ ││
│  │  │  │   updated_at: ISODate(...)                     │  │ ││
│  │  │  │   is_active: true                              │  │ ││
│  │  │  │ }                                              │  │ ││
│  │  │  └────────────────────────────────────────────────┘  │ ││
│  │  └──────────────────────────────────────────────────────┘ ││
│  │                                                            ││
│  │  ┌──────────────────────────────────────────────────────┐ ││
│  │  │  Dynamic Collections (Per Organization)              │ ││
│  │  │  • org_acme_corp                                     │ ││
│  │  │  • org_tech_solutions                                │ ││
│  │  │  • org_startup_inc                                   │ ││
│  │  │  • org_enterprise_co                                 │ ││
│  │  │  • ... (Created dynamically)                         │ ││
│  │  └──────────────────────────────────────────────────────┘ ││
│  └────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

## Request Flow Diagrams

### 1️⃣ Create Organization Flow
```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     │ POST /api/v1/org/create
     │ {organization_name, email, password}
     ▼
┌─────────────────┐
│  API Routes     │
│  (Validation)   │
└────┬────────────┘
     │
     │ Pydantic validates input
     ▼
┌──────────────────────────┐
│  OrganizationService     │
│  create_organization()   │
└────┬─────────────────────┘
     │
     ├──► 1. Check if org name exists
     │    └──► organizations.find_one({name})
     │         ✓ If exists → Error 400
     │
     ├──► 2. Check if email exists
     │    └──► organizations.find_one({email})
     │         ✓ If exists → Error 400
     │
     ├──► 3. Hash password
     │    └──► SecurityUtils.get_password_hash()
     │         └──► bcrypt.hashpw()
     │
     ├──► 4. Generate collection name
     │    └──► "org_" + sanitize(name)
     │         Example: "org_acme_corp"
     │
     ├──► 5. Insert into master collection
     │    └──► organizations.insert_one({
     │              organization_name,
     │              collection_name,
     │              admin_email,
     │              admin_password (hashed),
     │              created_at,
     │              updated_at
     │         })
     │
     └──► 6. Create dynamic collection
          └──► db[collection_name].insert_one({
                    schema_version: "1.0",
                    initialized_at,
                    organization_id
               })
     │
     ▼
┌─────────────────────────┐
│  Response 201 Created   │
│  {id, name, email, ...} │
└─────────────────────────┘
```

### 2️⃣ Admin Login Flow
```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     │ POST /api/v1/admin/login
     │ {email, password}
     ▼
┌─────────────────┐
│  API Routes     │
└────┬────────────┘
     │
     ▼
┌──────────────────────────┐
│  OrganizationService     │
│  authenticate_admin()    │
└────┬─────────────────────┘
     │
     ├──► 1. Find organization by email
     │    └──► organizations.find_one({admin_email})
     │         ✓ Not found → Error 401
     │
     ├──► 2. Verify password
     │    └──► SecurityUtils.verify_password()
     │         └──► bcrypt.checkpw()
     │              ✓ Invalid → Error 401
     │
     └──► 3. Create JWT token
          └──► SecurityUtils.create_access_token({
                    email,
                    organization_id,
                    organization_name,
                    exp: now + 30 minutes
               })
               └──► jwt.encode(payload, SECRET_KEY)
     │
     ▼
┌─────────────────────────┐
│  Response 200 OK        │
│  {access_token, type}   │
└─────────────────────────┘
```

### 3️⃣ Get Organization Flow
```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     │ GET /api/v1/org/get?organization_name=Acme Corp
     ▼
┌─────────────────┐
│  API Routes     │
└────┬────────────┘
     │
     ▼
┌──────────────────────────┐
│  OrganizationService     │
│  get_organization()      │
└────┬─────────────────────┘
     │
     └──► Query master collection
          └──► organizations.find_one({
                    organization_name
               })
               ✓ Not found → Error 404
     │
     ▼
┌─────────────────────────┐
│  Response 200 OK        │
│  {id, name, email, ...} │
└─────────────────────────┘
```

### 4️⃣ Update Organization Flow
```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     │ PUT /api/v1/org/update
     │ {organization_name, email, password}
     ▼
┌─────────────────┐
│  API Routes     │
└────┬────────────┘
     │
     ▼
┌──────────────────────────┐
│  OrganizationService     │
│  update_organization()   │
└────┬─────────────────────┘
     │
     ├──► 1. Find existing organization
     │    └──► organizations.find_one({old_name})
     │         ✓ Not found → Error 404
     │
     ├──► 2. Check new name availability
     │    └──► organizations.find_one({new_name})
     │         ✓ Exists → Error 400
     │
     ├──► 3. Hash new password
     │    └──► SecurityUtils.get_password_hash()
     │
     ├──► 4. Generate new collection name
     │    └──► "org_" + sanitize(new_name)
     │
     ├──► 5. Migrate data (if collection name changed)
     │    └──► Copy all documents: old → new
     │    └──► Drop old collection
     │
     └──► 6. Update master collection
          └──► organizations.update_one({
                    organization_name: new_name,
                    collection_name: new_collection,
                    admin_email: new_email,
                    admin_password: new_hash,
                    updated_at: now
               })
     │
     ▼
┌─────────────────────────┐
│  Response 200 OK        │
│  {updated org details}  │
└─────────────────────────┘
```

### 5️⃣ Delete Organization Flow (Protected)
```
┌──────────┐
│  Client  │
└────┬─────┘
     │
     │ DELETE /api/v1/org/delete
     │ Authorization: Bearer <token>
     ▼
┌─────────────────────────┐
│  Auth Middleware        │
│  get_current_user()     │
└────┬────────────────────┘
     │
     ├──► 1. Extract token from header
     │
     ├──► 2. Decode & validate token
     │    └──► SecurityUtils.decode_token()
     │         └──► jwt.decode()
     │              ✓ Invalid → Error 401
     │              ✓ Expired → Error 401
     │
     └──► 3. Extract user email & org_id
     │
     ▼
┌──────────────────────────┐
│  OrganizationService     │
│  delete_organization()   │
└────┬─────────────────────┘
     │
     ├──► 1. Find organization
     │    └──► organizations.find_one({name})
     │         ✓ Not found → Error 404
     │
     ├──► 2. Verify user is admin
     │    └──► Compare: token.email == org.admin_email
     │         ✓ Not match → Error 403
     │
     ├──► 3. Drop organization collection
     │    └──► db.drop_collection(org.collection_name)
     │
     └──► 4. Delete from master collection
          └──► organizations.delete_one({_id})
     │
     ▼
┌─────────────────────────┐
│  Response 200 OK        │
│  {success message}      │
└─────────────────────────┘
```

## Component Interaction Diagram
```
┌─────────────────────────────────────────────────────────┐
│                   APPLICATION LAYERS                    │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐    ┌──────────────┐                 │
│  │   routes.py  │───▶│ dependencies │                 │
│  │  (Endpoints) │    │   (Auth)     │                 │
│  └───────┬──────┘    └──────────────┘                 │
│          │                                              │
│          ▼                                              │
│  ┌───────────────────────┐     ┌──────────────┐       │
│  │ organization_service  │────▶│   security   │       │
│  │     (Business)        │     │   (Utils)    │       │
│  └───────┬───────────────┘     └──────────────┘       │
│          │                                              │
│          ▼                                              │
│  ┌───────────────────────┐                             │
│  │     database.py       │                             │
│  │  (MongoDB Connection) │                             │
│  └───────┬───────────────┘                             │
└──────────┼─────────────────────────────────────────────┘
           │
           ▼
    ┌─────────────┐
    │   MongoDB   │
    │  Database   │
    └─────────────┘
```

## Technology Stack
```
┌─────────────────────────────────────┐
│         FRONTEND/CLIENT             │
│  • Web Browser                      │
│  • Mobile App                       │
│  • API Client (Postman)             │
└────────────┬────────────────────────┘
             │ HTTP/JSON
┌────────────▼────────────────────────┐
│         BACKEND API                 │
│  • FastAPI 0.104.1                  │
│  • Uvicorn (ASGI Server)            │
│  • Pydantic (Validation)            │
└────────────┬────────────────────────┘
             │
┌────────────▼────────────────────────┐
│         AUTHENTICATION              │
│  • JWT (python-jose)                │
│  • Bcrypt (password hashing)        │
└─────────────────────────────────────┘
             │
┌────────────▼────────────────────────┐
│         DATABASE                    │
│  • MongoDB 4.4+                     │
│  • Motor (Async Driver)             │
│  • PyMongo (Sync Driver)            │
└─────────────────────────────────────┘
```

## Security Architecture
```
┌──────────────────────────────────────────┐
│           Security Layers                │
├──────────────────────────────────────────┤
│                                          │
│  1. INPUT VALIDATION                     │
│     └─► Pydantic Models                  │
│         • Email format validation        │
│         • Password min length (8 chars)  │
│         • Organization name validation   │
│                                          │
│  2. AUTHENTICATION                       │
│     └─► JWT Tokens                       │
│         • 30-minute expiration           │
│         • Signed with SECRET_KEY         │
│         • Contains: email, org_id        │
│                                          │
│  3. PASSWORD SECURITY                    │
│     └─► Bcrypt Hashing                   │
│         • Auto-salting                   │
│         • 12 rounds                      │
│         • Never store plain text         │
│                                          │
│  4. AUTHORIZATION                        │
│     └─► Role-Based Access Control        │
│         • Only org admin can delete      │
│         • Token validation per request   │
│                                          │
│  5. ENVIRONMENT SECURITY                 │
│     └─► .env file (not in git)          │
│         • SECRET_KEY hidden              │
│         • MongoDB credentials protected  │
│                                          │
└──────────────────────────────────────────┘
```

## Data Flow Summary
```
CREATE ORG:  Client → API → Validate → Hash Password → Store → Create Collection → Response
LOGIN:       Client → API → Verify Password → Generate JWT → Response
GET ORG:     Client → API → Query DB → Response
UPDATE ORG:  Client → API → Verify → Migrate Collection → Update DB → Response
DELETE ORG:  Client → API → Auth Check → Delete Collection → Delete Record → Response
```

---

**Created by:** Backend Intern Assignment  
**Date:** December 2025  
**Technology:** FastAPI + MongoDB Multi-Tenant Architecture
