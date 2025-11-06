# Backend Architecture Explained

## Overview

This is a **production-ready authentication system** built with **FastAPI** (Python web framework) that implements JWT-based authentication with access and refresh tokens, role-based access control (RBAC), and multi-application permissions.

---

## 🏗️ Architecture Layers

```
┌─────────────────────────────────────────┐
│         API Layer (FastAPI)             │
│  - HTTP endpoints                       │
│  - Request/Response handling            │
│  - CORS middleware                      │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│      Business Logic Layer               │
│  - Authentication logic                 │
│  - Token generation/validation          │
│  - Password hashing                     │
│  - Authorization checks                 │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│      Data Access Layer (SQLAlchemy)     │
│  - ORM models                           │
│  - Database queries                     │
│  - Relationships                        │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         Database (MySQL)                │
│  - User data                            │
│  - Roles & Applications                 │
│  - Refresh tokens                       │
└─────────────────────────────────────────┘
```

---

## 📁 Project Structure Breakdown

### 1. **app/main.py** - Application Entry Point

```python
FastAPI app initialization
    ↓
CORS middleware setup (for frontend communication)
    ↓
Router registration (auth, users)
    ↓
Health check endpoints
```

**What it does:**
- Creates the FastAPI application instance
- Configures CORS to allow requests from the Angular frontend
- Registers authentication and user management routes
- Provides `/health` endpoint for monitoring

---

### 2. **app/core/** - Core Configuration & Security

#### **config.py** - Environment Configuration
```python
Loads from .env file:
├── DATABASE_URL (MySQL connection string)
├── JWT_SECRET (for signing tokens)
├── ACCESS_TTL_MIN (access token expiry: 15 min)
├── REFRESH_TTL_DAYS (refresh token expiry: 7 days)
└── CORS_ORIGINS (allowed frontend URLs)
```

#### **security.py** - Security Utilities

**Password Hashing (bcrypt):**
```python
hash_password("mypassword") 
    ↓
bcrypt generates salt
    ↓
Hashes password with salt
    ↓
Returns: "$2b$12$abc123..." (60 chars)
```

**Why bcrypt?**
- Industry standard for password hashing
- Automatically handles salting
- Computationally expensive (slows down brute-force attacks)
- **Limit: 72 bytes** (that's why we use SHA256 for JWT tokens)

**Refresh Token Hashing (SHA256):**
```python
hash_refresh_token("very_long_jwt_token...") 
    ↓
SHA256 hash (fixed 64 chars)
    ↓
Used for database storage & comparison
```

**JWT Token Generation:**
```python
Access Token (15 min expiry):
{
  "sub": "user_id",
  "email": "user@example.com",
  "name": "John Doe",
  "roles": ["USER", "ADMIN"],
  "apps": [{...}],
  "exp": timestamp,
  "iat": timestamp
}

Refresh Token (7 day expiry):
{
  "sub": "user_id",
  "type": "refresh",
  "exp": timestamp,
  "iat": timestamp
}
```

---

### 3. **app/models/models.py** - Database Schema (ORM)

**SQLAlchemy ORM** maps Python classes to database tables:

```python
User Model → tbl_users table
    ├── userId (Primary Key)
    ├── userName
    ├── userEmail (Unique, Indexed)
    ├── passwordHash (bcrypt hash)
    ├── isActive (Boolean)
    ├── createdAt (Timestamp)
    └── modifiedAt (Timestamp)

Role Model → tbl_role table
    ├── roleId (Primary Key)
    └── roleName (e.g., "ADMIN", "USER")

Application Model → tbl_applications table
    ├── appId (Primary Key)
    ├── appKey (Unique identifier)
    └── appName (Display name)

RefreshToken Model → tbl_refresh_tokens table
    ├── tokenId (Primary Key)
    ├── userId (Foreign Key → User)
    ├── tokenHash (SHA256 hash)
    ├── issuedAt (Timestamp)
    ├── expiresAt (Timestamp, Indexed)
    └── revoked (Boolean)
```

**Relationships:**
```
User ←→ Role (Many-to-Many via tbl_user_role)
User ←→ Application (Many-to-Many via tbl_user_app)
User → RefreshToken (One-to-Many)
```

---

### 4. **app/schemas/schemas.py** - Request/Response Validation

**Pydantic Models** validate incoming/outgoing data:

```python
RegisterRequest:
├── name: str
├── email: EmailStr (validates format)
└── password: str (min 8 chars)

LoginRequest:
├── email: str
└── password: str

TokenResponse:
├── accessToken: str (JWT)
├── refreshToken: str (JWT)
└── expiresIn: int (seconds)

UserResponse:
├── userId: int
├── userName: str
├── userEmail: str
├── isActive: bool
├── roles: List[str]
└── applications: List[dict]
```

---

### 5. **app/api/auth.py** - Authentication Endpoints

#### **POST /auth/register** - User Registration

```
1. Check if email already exists
2. Validate password strength:
   - Min 8 characters
   - Has uppercase letter
   - Has lowercase letter
   - Has digit OR special character
3. Hash password with bcrypt
4. Create user record
5. Assign default "USER" role
6. Return success message
```

#### **POST /auth/login** - User Login

```
1. Rate limiting check (5 seconds between attempts)
2. Find user by email
3. Verify password (bcrypt.checkpw)
4. Check if account is active
5. Load user's roles and applications
6. Generate access token (15 min)
7. Generate refresh token (7 days)
8. Hash refresh token (SHA256)
9. Store hashed refresh token in database
10. Return both tokens
```

**Example Login Flow:**
```
User enters: email="admin@example.com", password="Admin@123"
    ↓
Backend queries database for user
    ↓
bcrypt.checkpw(plain="Admin@123", hashed="$2b$12...")
    ↓
If valid, load roles: ["ADMIN", "USER"]
    ↓
Load apps: [CRM, Analytics, ...]
    ↓
Create access_token with user info + roles + apps
    ↓
Create refresh_token with just user_id
    ↓
Hash refresh_token with SHA256
    ↓
Store hash in tbl_refresh_tokens
    ↓
Return both tokens to frontend
```

#### **POST /auth/refresh** - Token Refresh

```
1. Decode refresh token (JWT)
2. Verify token type is "refresh"
3. Extract user_id from token
4. Find user in database
5. Verify refresh token exists in database (not revoked)
6. Compare SHA256 hash of incoming token with stored hash
7. Mark old refresh token as revoked
8. Generate NEW access token
9. Generate NEW refresh token
10. Store new refresh token hash
11. Return new tokens
```

**Token Rotation:** Every refresh creates a new token and revokes the old one for security.

#### **POST /auth/logout** - User Logout

```
1. Decode refresh token
2. Find matching token in database
3. Mark token as revoked
4. Return success message
```

---

### 6. **app/api/users.py** - User Management

#### **GET /me** - Get Current User

```
1. Extract Authorization header
2. Parse Bearer token (access token)
3. Decode JWT token
4. Extract user_id from token
5. Query database for user
6. Load relationships (roles, applications)
7. Return user data
```

**Endpoint Protection:**
```python
@router.get("/me", dependencies=[Depends(get_current_user)])
```
The `get_current_user` dependency validates the access token before allowing access.

---

### 7. **app/db/database.py** - Database Connection

```python
SQLAlchemy Engine
    ↓
Creates connection pool to MySQL
    ↓
SessionLocal (database session factory)
    ↓
get_db() dependency injection
    ↓
Provides session to endpoints
    ↓
Automatic session cleanup (finally block)
```

**Connection String:**
```
mysql+pymysql://root:password@localhost:3306/sanrachna_ai
    ↑         ↑         ↑        ↑           ↑         ↑
  driver   username  password  host        port    database
```

---

## 🔐 Security Features Implemented

### 1. **Password Security**
- **Bcrypt hashing** with automatic salt generation
- **Password strength validation** (uppercase, lowercase, digit/special)
- **No plain text storage** - only hashed passwords stored

### 2. **Token Security**
- **JWT tokens** signed with secret key (HMAC-SHA256)
- **Short-lived access tokens** (15 minutes)
- **Long-lived refresh tokens** (7 days)
- **Token rotation** on refresh (prevents replay attacks)
- **Refresh token revocation** on logout

### 3. **Rate Limiting**
- **5-second cooldown** between login attempts per email
- Prevents brute-force attacks

### 4. **CORS Protection**
- **Whitelist** of allowed origins
- Only frontend URLs can make requests

### 5. **SQL Injection Prevention**
- **SQLAlchemy ORM** parameterized queries
- No raw SQL strings

---

## 🔄 Request/Response Flow Examples

### **Registration Flow**

```
Frontend POST → /auth/register
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePass123"
}
    ↓
Backend validates email format (Pydantic)
    ↓
Checks password strength
    ↓
Hashes password with bcrypt
    ↓
Inserts into tbl_users
    ↓
Assigns "USER" role
    ↓
← Returns 201 Created
{
  "message": "registered"
}
```

### **Login Flow**

```
Frontend POST → /auth/login
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
    ↓
Backend queries database
    ↓
Verifies password with bcrypt
    ↓
Loads roles: ["USER"]
    ↓
Loads apps: []
    ↓
Creates JWT tokens
    ↓
Stores refresh token hash
    ↓
← Returns 200 OK
{
  "accessToken": "eyJhbGc...",
  "refreshToken": "eyJhbGc...",
  "expiresIn": 900
}
```

### **Protected Endpoint Access**

```
Frontend GET → /me
Headers: Authorization: Bearer eyJhbGc...
    ↓
Backend extracts token
    ↓
Decodes JWT
    ↓
Validates signature
    ↓
Checks expiration
    ↓
Extracts user_id from "sub" claim
    ↓
Queries database for user
    ↓
← Returns 200 OK
{
  "userId": 1,
  "userName": "John Doe",
  "userEmail": "john@example.com",
  "roles": ["USER"],
  "applications": []
}
```

---

## 🗄️ Database Schema

### **Core Tables:**

```sql
tbl_users
├── userId (INT, PK, AUTO_INCREMENT)
├── userName (VARCHAR 120)
├── userEmail (VARCHAR 255, UNIQUE, INDEX)
├── passwordHash (VARCHAR 255)
├── isActive (BOOLEAN, DEFAULT 1)
├── createdAt (DATETIME, DEFAULT CURRENT_TIMESTAMP)
└── modifiedAt (DATETIME, ON UPDATE CURRENT_TIMESTAMP)

tbl_role
├── roleId (INT, PK, AUTO_INCREMENT)
└── roleName (VARCHAR 64, UNIQUE)

tbl_applications
├── appId (INT, PK, AUTO_INCREMENT)
├── appKey (VARCHAR 64, UNIQUE)
└── appName (VARCHAR 128)

tbl_refresh_tokens
├── tokenId (INT, PK, AUTO_INCREMENT)
├── userId (INT, FK → tbl_users.userId, INDEX)
├── tokenHash (VARCHAR 255)
├── issuedAt (DATETIME, DEFAULT CURRENT_TIMESTAMP)
├── expiresAt (DATETIME, INDEX)
└── revoked (BOOLEAN, DEFAULT 0)

tbl_user_role (Junction Table)
├── userId (INT, FK, PK)
└── roleId (INT, FK, PK)

tbl_user_app (Junction Table)
├── userId (INT, FK, PK)
└── appId (INT, FK, PK)
```

### **Indexes for Performance:**
- `userEmail` (for fast login lookups)
- `userId` in refresh_tokens (for token queries)
- `expiresAt` in refresh_tokens (for cleanup queries)

---

## 🔄 Token Lifecycle

### **Access Token:**
```
Created at login → 15 minutes lifetime → Expires → Need to refresh
```

### **Refresh Token:**
```
Created at login
    ↓
Stored in database (hashed)
    ↓
Used to get new access token
    ↓
Old token revoked, new token issued
    ↓
7 days lifetime
    ↓
Expires or revoked at logout
```

---

## 🛡️ Why This Architecture?

### **Separation of Concerns:**
- **API layer** handles HTTP
- **Business logic** handles authentication
- **Data layer** handles database
- **Models** define structure
- **Schemas** validate data

### **Security Best Practices:**
- **No passwords in tokens** (only in database, hashed)
- **Short-lived access tokens** (minimize damage if stolen)
- **Token rotation** (prevents replay attacks)
- **Database-backed refresh tokens** (can be revoked)

### **Scalability:**
- **Connection pooling** for database
- **Stateless JWT tokens** (no session storage needed)
- **Easy to add more roles/apps** (relational design)

### **Maintainability:**
- **Type hints** everywhere (Python type checking)
- **Pydantic validation** (automatic API docs)
- **SQLAlchemy ORM** (database abstraction)
- **FastAPI** (automatic OpenAPI docs at `/docs`)

---

## 🔍 How Data Flows

### **User Registration:**
```
Request → Validation → Password Hash → Database Insert → Role Assignment → Response
```

### **User Login:**
```
Request → Credentials Check → Role/App Load → Token Generation → Token Storage → Response
```

### **API Call with Token:**
```
Request → Token Extraction → JWT Decode → User Lookup → Data Fetch → Response
```

### **Token Refresh:**
```
Request → Token Decode → DB Verification → Old Token Revoke → New Token Generate → Response
```

---

## 📊 Key Technologies

| Technology | Purpose | Why? |
|-----------|---------|------|
| **FastAPI** | Web framework | Fast, modern, auto-docs, async support |
| **SQLAlchemy** | ORM | Database abstraction, type-safe queries |
| **Alembic** | Migrations | Version control for database schema |
| **Pydantic** | Validation | Type-safe request/response handling |
| **bcrypt** | Password hashing | Industry standard, slow by design |
| **python-jose** | JWT tokens | Standard JWT implementation |
| **PyMySQL** | MySQL driver | Pure Python MySQL connector |

---

## 🎯 Summary

This backend implements a **complete authentication system** with:

✅ **User registration** with email validation  
✅ **Secure login** with bcrypt password hashing  
✅ **JWT tokens** (access + refresh)  
✅ **Token refresh** with rotation  
✅ **Role-based access control** (RBAC)  
✅ **Multi-application permissions**  
✅ **Token revocation** on logout  
✅ **Rate limiting** for security  
✅ **Database-backed sessions**  
✅ **CORS protection**  
✅ **Type-safe API** with Pydantic  
✅ **Auto-generated docs** at `/docs`  

The architecture follows **industry best practices** for security, scalability, and maintainability!
