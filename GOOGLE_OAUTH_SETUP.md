# Google OAuth Setup Guide

This guide will help you set up Google OAuth login for the Universal Login system.

## Prerequisites
- A Google account
- Access to [Google Cloud Console](https://console.cloud.google.com/)

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click on the project dropdown at the top
3. Click **"NEW PROJECT"**
4. Enter project name: `Universal Login System`
5. Click **"CREATE"**

## Step 2: Enable Google+ API

1. In your project, go to **APIs & Services** > **Library**
2. Search for **"Google+ API"**
3. Click on it and press **"ENABLE"**

## Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** > **OAuth consent screen**
2. Choose **External** (unless you have a Google Workspace)
3. Click **"CREATE"**

Fill in the following:
- **App name**: Universal Login System
- **User support email**: Your email
- **App logo**: (Optional)
- **App domain**: Leave blank for development
- **Developer contact**: Your email

4. Click **"SAVE AND CONTINUE"**
5. On the Scopes page, click **"ADD OR REMOVE SCOPES"**
6. Add these scopes:
   - `openid`
   - `email`
   - `profile`
7. Click **"UPDATE"** and then **"SAVE AND CONTINUE"**
8. Add test users (your email) during development
9. Click **"SAVE AND CONTINUE"**

## Step 4: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **"CREATE CREDENTIALS"** > **"OAuth client ID"**
3. Choose **"Web application"**
4. Fill in:
   - **Name**: Universal Login Web Client
   - **Authorized JavaScript origins**:
     - `http://localhost:4200`
     - `http://localhost:4201`
   - **Authorized redirect URIs**:
     - `http://localhost:4200/auth/google/callback`
     - `http://localhost:4201/auth/google/callback`

5. Click **"CREATE"**
6. **IMPORTANT**: Copy the Client ID and Client Secret shown

Example:
```
Client ID: 123456789-abcdefghijklmnopqrstuvwxyz.apps.googleusercontent.com
Client Secret: GOCSPX-abcdefghijklmnopqrstuvwxyz
```

## Step 5: Update Backend Configuration

1. Open `/backend/.env` file
2. Add your Google OAuth credentials:

```bash
# Google OAuth Configuration
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
GOOGLE_REDIRECT_URI=http://localhost:4201/auth/google/callback
```

Replace `YOUR_CLIENT_ID_HERE` and `YOUR_CLIENT_SECRET_HERE` with your actual credentials.

## Step 6: Update Frontend Configuration

1. Open `/frontend/universal-login-ui/src/environments/environment.ts`
2. Update the `googleClientId`:

```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000',
  googleClientId: 'YOUR_CLIENT_ID_HERE.apps.googleusercontent.com'
};
```

3. Open `/frontend/universal-login-ui/src/index.html`
4. Update the meta tag:

```html
<meta name="google-signin-client_id" content="YOUR_CLIENT_ID_HERE.apps.googleusercontent.com">
```

## Step 7: Install Backend Dependencies

```bash
cd backend
source venv/bin/activate  # Activate virtual environment
pip install -r requirements.txt
```

This will install the new Google OAuth libraries:
- `google-auth`
- `google-auth-oauthlib`
- `google-auth-httplib2`

## Step 8: Run Database Migration

```bash
# Still in backend directory with venv activated
alembic upgrade head
```

This adds the OAuth fields (`oauthProvider`, `oauthId`) to the `tbl_users` table.

## Step 9: Start the Servers

### Terminal 1 - Backend:
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### Terminal 2 - Frontend:
```bash
cd frontend/universal-login-ui
npm start
```

The app will run on `http://localhost:4201`

## Step 10: Test Google Login

1. Open browser to `http://localhost:4201/login`
2. You should see the **"Sign in with Google"** button
3. Click it and sign in with your Google account
4. After successful authentication, you'll be redirected to the dashboard

## How It Works

### Backend Flow:
1. Frontend sends Google ID token to `/auth/google` endpoint
2. Backend verifies token with Google's servers
3. Extracts user info (email, name, Google user ID)
4. Checks if user exists by email:
   - **Exists**: Updates OAuth info and logs in
   - **New**: Creates user with `oauthProvider='google'` and assigns USER role
5. Generates JWT access and refresh tokens
6. Returns tokens to frontend

### Frontend Flow:
1. Google Sign-In button loaded from Google's CDN
2. User clicks button → Google OAuth popup
3. User authenticates → Google returns ID token
4. Frontend sends token to backend
5. Backend validates and returns JWT tokens
6. Frontend stores tokens and redirects to dashboard

## Database Schema Changes

New fields in `tbl_users`:
```sql
oauthProvider VARCHAR(50)    -- 'google', 'github', etc. (NULL for regular users)
oauthId VARCHAR(255)         -- Google user ID (NULL for regular users)
passwordHash VARCHAR(255)    -- Now NULLABLE (NULL for OAuth users)
```

## User Types

After implementation, your system supports:

1. **Regular Users**: Created via `/auth/register` with email/password
   - `oauthProvider = NULL`
   - `passwordHash = bcrypt hash`

2. **Google Users**: Created via `/auth/google`
   - `oauthProvider = 'google'`
   - `oauthId = Google user ID`
   - `passwordHash = NULL`

3. **Hybrid Users**: Regular user who later logs in with Google
   - System updates `oauthProvider` and `oauthId`
   - Can use both login methods

## Security Notes

1. **Token Verification**: Backend verifies Google tokens with Google's servers
2. **Email Verification**: Only accepts verified Google emails
3. **Same Roles**: Google users get same default USER role as regular signup
4. **Token Storage**: Uses same JWT token system for both login types

## Troubleshooting

### Error: "Invalid Google token"
- Check that Client ID matches in frontend and backend
- Ensure token is sent correctly from frontend

### Error: "Google email not verified"
- User must verify their Google email first
- Check Google account verification status

### Error: "Authorized JavaScript origins" mismatch
- Add your frontend URL to Google Console
- Make sure to include protocol (http://)

### Google button not showing
- Check browser console for errors
- Verify Google script is loading
- Check Client ID in environment.ts and index.html

## Production Deployment

When deploying to production:

1. Update **Authorized JavaScript origins** in Google Console:
   - Add your production domain: `https://yourdomain.com`

2. Update **Authorized redirect URIs**:
   - Add: `https://yourdomain.com/auth/google/callback`

3. Update environment files:
   - Backend `.env`: Update `GOOGLE_REDIRECT_URI` and `CORS_ORIGINS`
   - Frontend `environment.prod.ts`: Update `apiUrl` and keep `googleClientId`

4. Publish OAuth consent screen (remove test mode)

## Testing with Different Users

You can test with multiple Google accounts:
- Each Google account creates a separate user in your database
- Same email cannot be used for both regular signup and Google login
- First login method determines the account type

## Support

For Google OAuth specific issues:
- [Google OAuth Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Google Sign-In Guide](https://developers.google.com/identity/gsi/web/guides/overview)

For implementation issues:
- Check backend logs: `uvicorn` console output
- Check frontend console: Browser DevTools
- Verify database: Check `tbl_users` table for OAuth fields
