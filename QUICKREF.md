# Universal Login - Quick Reference

## 🚀 Quick Start Commands

```bash
# Setup (first time only)
./setup.sh

# Run Backend (Terminal 1)
./run-backend.sh

# Run Frontend (Terminal 2)
./run-frontend.sh
```

## 🔗 URLs

- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 👤 Test Accounts

| Email                 | Password      | Roles         | Apps                      |
|-----------------------|---------------|---------------|---------------------------|
| admin@example.com     | Admin@123     | ADMIN, USER   | All (5 apps)              |
| manager@example.com   | Manager@123   | MANAGER, USER | CRM, Analytics, HR        |
| alice@example.com     | Alice@123     | USER          | CRM, Analytics            |
| bob@example.com       | Bob@123456    | USER          | Billing, Inventory        |

## 🔐 Token Lifetimes

- **Access Token**: 15 minutes
- **Refresh Token**: 7 days

## 📡 API Endpoints

### Authentication

```bash
# Register
POST /auth/register
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePass123!"
}

# Login
POST /auth/login
{
  "email": "john@example.com",
  "password": "SecurePass123!"
}

# Refresh Token
POST /auth/refresh
{
  "refreshToken": "eyJ0eXAi..."
}

# Logout
POST /auth/logout
{
  "refreshToken": "eyJ0eXAi..."
}

# Get Profile (requires Bearer token)
GET /me
Authorization: Bearer eyJ0eXAi...
```

## 🔧 Common Tasks

### Backend

```bash
cd backend
source venv/bin/activate

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Seed database
python seed.py

# Run tests
pytest test_security.py -v

# Start server
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend/universal-login-ui

# Install dependencies
npm install

# Start dev server
npm start

# Build for production
npm run build --prod

# Run linter
ng lint
```

## 📁 Key Files

### Backend
- `app/main.py` - FastAPI application
- `app/api/auth.py` - Authentication endpoints
- `app/core/security.py` - Security utilities
- `app/models/models.py` - Database models
- `.env` - Environment configuration

### Frontend
- `src/app/app.routes.ts` - Route definitions
- `src/app/services/auth.service.ts` - Auth logic
- `src/app/interceptors/auth.interceptor.ts` - HTTP interceptor
- `src/app/guards/auth.guard.ts` - Route guard

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
lsof -i :8000

# Check database connection
mysql -u root -p -e "SHOW DATABASES;"
```

### Frontend errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Check Angular CLI version
ng version
```

### Database issues
```bash
# Reset database
alembic downgrade base
alembic upgrade head
python seed.py
```

### CORS errors
- Verify `CORS_ORIGINS` in backend `.env`
- Ensure backend is running on port 8000

## 🔑 Environment Variables

### Backend `.env`
```env
DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/db_name
JWT_SECRET=your-secret-key-here
ACCESS_TTL_MIN=15
REFRESH_TTL_DAYS=7
CORS_ORIGINS=http://localhost:4200
```

### Frontend `environment.ts`
```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000'
};
```

## 📊 Database Schema

Tables:
- `tbl_users` - User accounts
- `tbl_role` - System roles
- `tbl_applications` - Available apps
- `tbl_user_role` - User-role mapping
- `tbl_user_app` - User-app access
- `tbl_refresh_tokens` - Token storage

## 🎯 Feature Checklist

- [x] User registration
- [x] User login
- [x] JWT access tokens
- [x] JWT refresh tokens
- [x] Token rotation
- [x] Role-based access
- [x] Multi-app permissions
- [x] Password validation
- [x] Automatic token refresh
- [x] Protected routes
- [x] Logout with revocation
- [x] User dashboard

## 📞 Support

- Check `README.md` for detailed documentation
- Check `PROJECT_OVERVIEW.md` for architecture details
- Visit `/docs` endpoint for API documentation
- Review browser console for frontend errors
- Check server logs for backend errors

## 🔒 Password Requirements

- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit OR special character

Valid: `Password123`, `MyPass@word`, `Secure1Pass`
Invalid: `pass`, `password`, `PASSWORD123` (no lowercase)
