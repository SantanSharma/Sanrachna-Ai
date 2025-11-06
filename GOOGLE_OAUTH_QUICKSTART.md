# Google OAuth Login - Quick Start Guide

## 🚀 Quick Setup (5 minutes)

### Step 1: Get Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Navigate to **APIs & Services** > **Credentials**
4. Click **CREATE CREDENTIALS** > **OAuth client ID**
5. Configure:
   - Application type: **Web application**
   - Authorized JavaScript origins: `http://localhost:4201`
   - Authorized redirect URIs: `http://localhost:4201/auth/google/callback`
6. Copy the **Client ID** and **Client Secret**

### Step 2: Configure Backend

Edit `backend/.env`:
```bash
# Add these lines (replace with your actual credentials)
GOOGLE_CLIENT_ID=123456789-abc...xyz.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-abc...xyz
GOOGLE_REDIRECT_URI=http://localhost:4201/auth/google/callback

# Update CORS
CORS_ORIGINS=http://localhost:4200,http://localhost:4201
```

### Step 3: Configure Frontend

Edit `frontend/universal-login-ui/src/environments/environment.ts`:
```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000',
  googleClientId: '123456789-abc...xyz.apps.googleusercontent.com'  // Your Client ID
};
```

Edit `frontend/universal-login-ui/src/index.html`:
```html
<meta name="google-signin-client_id" content="123456789-abc...xyz.apps.googleusercontent.com">
```

### Step 4: Install & Migrate

```bash
# Backend
cd backend
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head

# Frontend (if needed)
cd ../frontend/universal-login-ui
npm install
```

### Step 5: Start Servers

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend/universal-login-ui
npm start
```

### Step 6: Test

1. Open `http://localhost:4201/login`
2. Click **"Sign in with Google"**
3. Authenticate with your Google account
4. You should be redirected to dashboard!

---

## 📊 Visual Flow

```
┌─────────────────────────────────────────────────────────────┐
│                        USER                                  │
│                    (Browser)                                 │
└────────────┬────────────────────────────────────────────────┘
             │
             │ Clicks "Sign in with Google"
             ▼
┌─────────────────────────────────────────────────────────────┐
│                   Google OAuth                               │
│               (accounts.google.com)                          │
│                                                              │
│  1. Shows login popup                                        │
│  2. User enters credentials                                  │
│  3. User consents to app access                              │
│  4. Returns ID Token to frontend                             │
└────────────┬────────────────────────────────────────────────┘
             │
             │ Google ID Token
             ▼
┌─────────────────────────────────────────────────────────────┐
│               Angular Frontend                               │
│           (localhost:4201)                                   │
│                                                              │
│  1. Receives Google ID token                                 │
│  2. Sends to backend:                                        │
│     POST /auth/google                                        │
│     { "token": "eyJhbGc..." }                                │
└────────────┬────────────────────────────────────────────────┘
             │
             │ HTTP Request
             ▼
┌─────────────────────────────────────────────────────────────┐
│               FastAPI Backend                                │
│             (localhost:8000)                                 │
│                                                              │
│  1. Receives token                                           │
│  2. Verifies with Google servers ✓                           │
│  3. Extracts user info:                                      │
│     - email                                                  │
│     - name                                                   │
│     - Google user ID                                         │
│  4. Checks database:                                         │
│     - User exists? → Login                                   │
│     - New user? → Create account                             │
│  5. Assigns USER role                                        │
│  6. Generates JWT tokens                                     │
└────────────┬────────────────────────────────────────────────┘
             │
             │ Checks/Creates User
             ▼
┌─────────────────────────────────────────────────────────────┐
│                  MySQL Database                              │
│              (sanrachna_ai)                                  │
│                                                              │
│  tbl_users:                                                  │
│  ┌───────────────────────────────────────────────┐         │
│  │ userId: 5                                      │         │
│  │ userName: "John Doe"                           │         │
│  │ userEmail: "john@gmail.com"                    │         │
│  │ passwordHash: NULL                             │         │
│  │ oauthProvider: "google"        ← NEW           │         │
│  │ oauthId: "1234567890"          ← NEW           │         │
│  │ isActive: TRUE                                 │         │
│  └───────────────────────────────────────────────┘         │
│                                                              │
│  tbl_user_role:                                              │
│  ┌───────────────────────────────────────────────┐         │
│  │ userId: 5, roleId: 2 (USER role)              │         │
│  └───────────────────────────────────────────────┘         │
│                                                              │
│  tbl_refresh_tokens:                                         │
│  ┌───────────────────────────────────────────────┐         │
│  │ tokenId: 42                                    │         │
│  │ userId: 5                                      │         │
│  │ tokenHash: "a3f5e9..."                         │         │
│  │ expiresAt: 2024-01-15 10:00:00                │         │
│  │ revoked: FALSE                                 │         │
│  └───────────────────────────────────────────────┘         │
└────────────┬────────────────────────────────────────────────┘
             │
             │ User Created/Authenticated
             ▼
┌─────────────────────────────────────────────────────────────┐
│               FastAPI Backend                                │
│                                                              │
│  Returns JWT Tokens:                                         │
│  {                                                           │
│    "accessToken": "eyJhbGc...",                              │
│    "refreshToken": "eyJhbGc...",                             │
│    "expiresIn": 900                                          │
│  }                                                           │
└────────────┬────────────────────────────────────────────────┘
             │
             │ Tokens Response
             ▼
┌─────────────────────────────────────────────────────────────┐
│               Angular Frontend                               │
│                                                              │
│  1. Stores tokens in localStorage                            │
│  2. Updates authentication state                             │
│  3. Redirects to /dashboard                                  │
└────────────┬────────────────────────────────────────────────┘
             │
             │ Navigate
             ▼
┌─────────────────────────────────────────────────────────────┐
│                   Dashboard Page                             │
│                                                              │
│  Welcome, John Doe!                                          │
│  Email: john@gmail.com                                       │
│  Roles: USER                                                 │
│  Apps: CRM, Analytics                                        │
│                                                              │
│  ✅ Logged in via Google                                     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎨 UI Preview

### Login Page with Google Button

```
┌────────────────────────────────────────────────┐
│                                                │
│         🌐 Universal Login                     │
│    Sign in to access your applications         │
│                                                │
│  ┌──────────────────────────────────────────┐ │
│  │ Email                                     │ │
│  │ [your@email.com                ]         │ │
│  └──────────────────────────────────────────┘ │
│                                                │
│  ┌──────────────────────────────────────────┐ │
│  │ Password                                  │ │
│  │ [••••••••••••••                 ]        │ │
│  └──────────────────────────────────────────┘ │
│                                                │
│  ┌──────────────────────────────────────────┐ │
│  │          [Sign In]                        │ │
│  └──────────────────────────────────────────┘ │
│                                                │
│  ─────────────── OR ───────────────           │
│                                                │
│  ┌──────────────────────────────────────────┐ │
│  │  🔵 Sign in with Google                  │ │
│  └──────────────────────────────────────────┘ │
│                                                │
│  Don't have an account? Sign up               │
│                                                │
└────────────────────────────────────────────────┘
```

---

## 🔍 What Gets Created

### 1. New Files
- `backend/alembic/versions/20241107_add_oauth_fields.py` - Database migration
- `GOOGLE_OAUTH_SETUP.md` - Detailed setup guide
- `GOOGLE_OAUTH_IMPLEMENTATION.md` - Implementation summary
- `GOOGLE_OAUTH_QUICKSTART.md` - This file

### 2. Modified Files

**Backend:**
- `requirements.txt` - Added Google libraries
- `app/core/config.py` - Added OAuth settings
- `app/models/models.py` - Added OAuth fields
- `app/schemas/schemas.py` - Added GoogleLoginRequest
- `app/api/auth.py` - Added /auth/google endpoint
- `.env.example` - Added OAuth config

**Frontend:**
- `src/environments/environment.ts` - Added googleClientId
- `src/app/models/auth.models.ts` - Added GoogleLoginRequest
- `src/app/services/auth.service.ts` - Added googleLogin()
- `src/app/login/login.component.ts` - Added Google login logic
- `src/app/login/login.component.html` - Added Google button
- `src/app/login/login.component.css` - Styled Google button
- `src/index.html` - Added Google meta tag

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Database has OAuth columns in tbl_users
- [ ] Google Sign-In button appears on login page
- [ ] Clicking button opens Google OAuth popup
- [ ] After Google auth, redirects to dashboard
- [ ] New user created in database with oauthProvider='google'
- [ ] User can logout and login again with Google
- [ ] Regular email/password login still works

---

## 🐛 Common Issues

### Issue 1: "Invalid Google token"
**Solution:** Verify Client ID matches in all 3 places:
1. `backend/.env` → GOOGLE_CLIENT_ID
2. `frontend/src/environments/environment.ts` → googleClientId
3. `frontend/src/index.html` → meta tag

### Issue 2: Google button not showing
**Solution:** Check browser console for errors. Ensure:
- Google GSI script is loading
- No CSP (Content Security Policy) blocking
- Client ID is valid

### Issue 3: CORS error
**Solution:** Update `backend/.env`:
```bash
CORS_ORIGINS=http://localhost:4200,http://localhost:4201
```

### Issue 4: Database migration fails
**Solution:** Check current migration status:
```bash
cd backend
source venv/bin/activate
alembic current
alembic upgrade head
```

---

## 📞 Need Help?

1. Check `GOOGLE_OAUTH_SETUP.md` for detailed setup instructions
2. Check `GOOGLE_OAUTH_IMPLEMENTATION.md` for technical details
3. Check `BACKEND_ARCHITECTURE.md` for overall system architecture
4. Check backend logs in terminal for error messages
5. Check browser console for frontend errors

---

## 🎉 Success!

Once configured, you have a production-ready authentication system with:

✅ Email/Password login
✅ Google OAuth login
✅ JWT token authentication
✅ Role-based access control
✅ Refresh token rotation
✅ Multi-application permissions
✅ Secure password hashing
✅ MySQL database
✅ Angular 17 frontend
✅ FastAPI backend

**Happy coding!** 🚀
