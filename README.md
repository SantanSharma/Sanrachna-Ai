# Universal Login System

A production-ready universal login system with **JWT-based authentication**, **token rotation**, and **multi-application access control**.

## 🏗️ Architecture

### **Tech Stack**

#### Backend
- **FastAPI** (Python 3.11+) - High-performance REST API
- **SQLAlchemy** - ORM for database interactions
- **Alembic** - Database migrations
- **MySQL** - Relational database
- **PyJWT** - JWT token management
- **Passlib[bcrypt]** - Password hashing
- **Pydantic** - Data validation

#### Frontend
- **Angular 17+** - Modern frontend framework
- **Standalone Components** - No NgModules
- **TypeScript** - Type-safe development
- **Reactive Forms** - Form handling
- **RxJS** - Reactive programming

### **Key Features**

✅ **Secure Authentication**
- Bcrypt password hashing
- JWT access tokens (15 min TTL)
- JWT refresh tokens (7 day TTL) with server-side storage
- Token rotation on refresh
- Token revocation on logout

✅ **Universal Login**
- Single sign-on for multiple applications
- Role-based access control (RBAC)
- Per-user application permissions

✅ **Security Best Practices**
- CORS configuration
- HTTP-only token storage recommendations
- Rate limiting on login attempts
- Password strength validation
- Server-side validation

✅ **Modern UI/UX**
- Responsive design
- Beautiful gradient UI
- Real-time validation feedback
- Loading states
- Error handling

---

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.11+** installed
- **Node.js 18+** and npm installed
- **MySQL 8.0+** server running
- **Git** (optional)

---

## 🚀 Quick Start

### 1️⃣ Database Setup

Create a MySQL database:

```bash
mysql -u root -p
```

```sql
CREATE DATABASE sanrachna_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### 2️⃣ Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create environment file:

```bash
cp .env.example .env
```

Edit `.env` with your database credentials:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/sanrachna_ai
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
ACCESS_TTL_MIN=15
REFRESH_TTL_DAYS=7
CORS_ORIGINS=http://localhost:4200
```

Run database migrations:

```bash
alembic upgrade head
```

Seed the database with sample data:

```bash
python seed.py
```

**Sample Users Created:**
```
Email: admin@example.com       | Password: Admin@123
Email: manager@example.com     | Password: Manager@123
Email: alice@example.com       | Password: Alice@123
Email: bob@example.com         | Password: Bob@123456
```

Run tests (optional):

```bash
pytest test_security.py -v
```

Start the backend server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

---

### 3️⃣ Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend/universal-login-ui
```

Install dependencies:

```bash
npm install
```

Update the API URL if needed in `src/environments/environment.ts`:

```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000'
};
```

Start the development server:

```bash
npm start
```

Frontend will be available at: **http://localhost:4200**

---

## 📱 Usage

### Login Flow

1. Navigate to **http://localhost:4200**
2. You'll be redirected to the login page
3. Enter credentials (use sample users from seed script)
4. Upon successful login, you'll be redirected to the dashboard
5. The dashboard shows your profile, roles, and accessible applications

### Sign Up Flow

1. Click "Sign up" on the login page
2. Enter your name, email, and password
3. Password must be at least 8 characters with uppercase, lowercase, and digit/special char
4. After successful registration, you'll be auto-logged in

### Token Refresh

- Access tokens expire after 15 minutes
- The frontend automatically refreshes tokens 2 minutes before expiry
- If a 401 error occurs, the interceptor attempts to refresh the token
- If refresh fails, user is logged out

### Logout

- Click the "Logout" button on the dashboard
- Refresh token is revoked on the server
- Local tokens are cleared
- User is redirected to login page

---

## 🔌 API Endpoints

### Authentication

**POST** `/auth/register`
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

**POST** `/auth/login`
```json
{
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

Response:
```json
{
  "accessToken": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refreshToken": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "expiresIn": 900
}
```

**POST** `/auth/refresh`
```json
{
  "refreshToken": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**POST** `/auth/logout`
```json
{
  "refreshToken": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### User Profile

**GET** `/me` (requires authentication)

Response:
```json
{
  "id": 1,
  "name": "Admin User",
  "email": "admin@example.com",
  "roles": ["ADMIN", "USER"],
  "apps": [
    {
      "id": 1,
      "key": "crm",
      "name": "Customer Relationship Management"
    }
  ]
}
```

---

## 🗄️ Database Schema

### Tables

**tbl_users**
- Primary user information
- Password hashes (bcrypt)
- Active/inactive status

**tbl_role**
- Available roles (ADMIN, USER, MANAGER)

**tbl_applications**
- Applications managed by the platform
- Unique app keys

**tbl_user_role** (many-to-many)
- Links users to roles

**tbl_user_app** (many-to-many)
- Links users to applications they can access

**tbl_refresh_tokens**
- Server-side refresh token storage
- Supports revocation
- Tracks expiry

---

## 🔐 Security Features

### Password Security
- Minimum 8 characters
- Requires uppercase, lowercase, and digit/special character
- Bcrypt hashing with automatic salt

### Token Security
- HS256 algorithm
- Short-lived access tokens (15 min)
- Refresh token rotation
- Server-side token storage and revocation
- Tokens include user ID, roles, and app access

### API Security
- CORS whitelist configuration
- Bearer token authentication
- Rate limiting on login endpoint
- Input validation with Pydantic
- SQL injection prevention via ORM

### Frontend Security
- Token stored in localStorage (consider HttpOnly cookies for production)
- Auth guard prevents unauthorized access
- HTTP interceptor handles token refresh
- Automatic logout on token expiry

---

## 🧪 Testing

### Backend Tests

Run unit tests:

```bash
cd backend
pytest test_security.py -v
```

Test coverage:
- Password hashing and verification
- JWT creation and decoding
- Token expiry
- Password validation

### Manual Testing

1. **Test Login**: Try valid/invalid credentials
2. **Test Registration**: Create new users with various passwords
3. **Test Token Refresh**: Wait for token to expire, verify auto-refresh
4. **Test Logout**: Verify token revocation
5. **Test Protected Routes**: Access `/me` without token, verify 401
6. **Test Multiple Apps**: Login with different users, verify app access

---

## 📦 Project Structure

```
universal-login/
├── backend/
│   ├── alembic/                 # Database migrations
│   │   ├── versions/
│   │   │   └── 001_initial_schema.py
│   │   └── env.py
│   ├── app/
│   │   ├── api/                 # API endpoints
│   │   │   ├── auth.py
│   │   │   ├── dependencies.py
│   │   │   └── users.py
│   │   ├── core/                # Core utilities
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── db/                  # Database setup
│   │   │   └── database.py
│   │   ├── models/              # SQLAlchemy models
│   │   │   └── models.py
│   │   ├── schemas/             # Pydantic schemas
│   │   │   └── schemas.py
│   │   └── main.py              # FastAPI app
│   ├── .env.example
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── seed.py
│   └── test_security.py
│
└── frontend/universal-login-ui/
    ├── src/
    │   ├── app/
    │   │   ├── guards/          # Route guards
    │   │   ├── interceptors/    # HTTP interceptors
    │   │   ├── models/          # TypeScript interfaces
    │   │   ├── services/        # Angular services
    │   │   ├── login/           # Login component
    │   │   ├── signup/          # Signup component
    │   │   ├── dashboard/       # Dashboard component
    │   │   ├── app.routes.ts    # Route configuration
    │   │   └── app.config.ts    # App configuration
    │   ├── environments/
    │   │   └── environment.ts
    │   └── styles.css
    ├── angular.json
    ├── package.json
    └── tsconfig.json
```

---

## 🚢 Production Deployment

### Backend

1. **Update environment variables**:
   - Use a strong `JWT_SECRET`
   - Set `DATABASE_URL` to production database
   - Update `CORS_ORIGINS` to frontend domain

2. **Database**:
   - Run migrations: `alembic upgrade head`
   - Don't seed with test data in production

3. **Deploy**:
   ```bash
   # Using Gunicorn with Uvicorn workers
   gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

4. **HTTPS**: Use a reverse proxy (Nginx) with SSL certificate

### Frontend

1. **Build for production**:
   ```bash
   npm run build --prod
   ```

2. **Update environment**: Create `environment.prod.ts` with production API URL

3. **Deploy**: Upload `dist/` folder to your hosting provider (Netlify, Vercel, S3, etc.)

### Security Recommendations

- Use HTTPS for all communications
- Consider HttpOnly cookies instead of localStorage for tokens
- Implement CSRF protection if using cookies
- Add request rate limiting
- Set up monitoring and logging
- Regular security audits
- Keep dependencies updated

---

## 🛠️ Troubleshooting

### Backend Issues

**Database connection error**:
- Verify MySQL is running
- Check DATABASE_URL in `.env`
- Ensure database exists

**Migration errors**:
- Drop all tables and re-run migrations
- Check for conflicting table names

**Import errors**:
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Issues

**CORS errors**:
- Verify backend CORS_ORIGINS includes `http://localhost:4200`
- Check that backend is running

**Token refresh not working**:
- Check browser console for errors
- Verify interceptor is registered in `app.config.ts`

**Routing issues**:
- Ensure RouterOutlet is in `app.component.html`
- Verify routes in `app.routes.ts`

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Angular Documentation](https://angular.dev/)
- [JWT.io](https://jwt.io/) - JWT debugger
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

## 📄 License

This project is provided as-is for educational and development purposes.

---

## 👥 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

## 🎯 Future Enhancements

- [ ] Two-factor authentication (2FA)
- [ ] Social login (Google, GitHub, etc.)
- [ ] Password reset via email
- [ ] Email verification on signup
- [ ] User profile management
- [ ] Admin panel for user management
- [ ] Audit logging
- [ ] Redis for token blacklist
- [ ] WebSocket support for real-time notifications
- [ ] Mobile app (React Native/Flutter)

---

## 📞 Support

For issues or questions:
- Create an issue in the repository
- Check existing documentation
- Review API docs at `/docs`

---

**Built with ❤️ using FastAPI and Angular**
