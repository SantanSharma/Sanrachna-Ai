from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict
from google.oauth2 import id_token
from google.auth.transport import requests
from app.db.database import get_db
from app.models.models import User, Role, RefreshToken
from app.schemas.schemas import (
    RegisterRequest, LoginRequest, TokenResponse, 
    RefreshRequest, MessageResponse, GoogleLoginRequest
)
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, decode_token, validate_password_strength,
    hash_refresh_token
)
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Simple in-memory rate limiting (IP -> last attempt timestamp)
login_attempts: Dict[str, datetime] = {}
RATE_LIMIT_SECONDS = 5


@router.post("/register", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    existing_user = db.query(User).filter(User.userEmail == request.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password strength
    is_valid, error_msg = validate_password_strength(request.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # Hash password
    password_hash = hash_password(request.password)
    
    # Create new user
    new_user = User(
        userName=request.name,
        userEmail=request.email,
        passwordHash=password_hash,
        isActive=True
    )
    
    db.add(new_user)
    db.flush()  # Get the user ID
    
    # Assign default USER role
    user_role = db.query(Role).filter(Role.roleName == "USER").first()
    if user_role:
        new_user.roles.append(user_role)
    
    db.commit()
    
    return MessageResponse(message="registered")


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and issue tokens."""
    # Simple rate limiting by email
    now = datetime.utcnow()
    last_attempt = login_attempts.get(request.email)
    if last_attempt and (now - last_attempt).total_seconds() < RATE_LIMIT_SECONDS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later."
        )
    
    login_attempts[request.email] = now
    
    # Find user
    user = db.query(User).filter(User.userEmail == request.email).first()
    if not user or not verify_password(request.password, user.passwordHash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.isActive:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Build JWT claims
    roles = [role.roleName for role in user.roles]
    apps = [
        {"id": app.appId, "key": app.appKey, "name": app.appName}
        for app in user.applications
    ]
    
    access_token_data = {
        "sub": str(user.userId),
        "email": user.userEmail,
        "name": user.userName,
        "roles": roles,
        "apps": apps
    }
    
    access_token = create_access_token(access_token_data)
    refresh_token = create_refresh_token(user.userId)
    
    # Store hashed refresh token in database
    refresh_hash = hash_refresh_token(refresh_token)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TTL_DAYS)
    
    db_refresh_token = RefreshToken(
        userId=user.userId,
        tokenHash=refresh_hash,
        expiresAt=expires_at
    )
    db.add(db_refresh_token)
    db.commit()
    
    return TokenResponse(
        accessToken=access_token,
        refreshToken=refresh_token,
        expiresIn=settings.ACCESS_TTL_MIN * 60
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh(request: RefreshRequest, db: Session = Depends(get_db)):
    """Refresh access token using refresh token."""
    # Decode refresh token
    payload = decode_token(request.refreshToken)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = int(payload.get("sub"))
    
    # Find user
    user = db.query(User).filter(User.userId == user_id).first()
    if not user or not user.isActive:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    # Verify token exists in database and is not revoked
    stored_tokens = db.query(RefreshToken).filter(
        RefreshToken.userId == user_id,
        RefreshToken.revoked == False,
        RefreshToken.expiresAt > datetime.utcnow()
    ).all()
    
    token_valid = False
    valid_token = None
    refresh_hash = hash_refresh_token(request.refreshToken)
    for stored_token in stored_tokens:
        if refresh_hash == stored_token.tokenHash:
            token_valid = True
            valid_token = stored_token
            break
    
    if not token_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found or revoked"
        )
    
    # Revoke old refresh token (token rotation)
    valid_token.revoked = True
    
    # Build new tokens
    roles = [role.roleName for role in user.roles]
    apps = [
        {"id": app.appId, "key": app.appKey, "name": app.appName}
        for app in user.applications
    ]
    
    access_token_data = {
        "sub": str(user.userId),
        "email": user.userEmail,
        "name": user.userName,
        "roles": roles,
        "apps": apps
    }
    
    new_access_token = create_access_token(access_token_data)
    new_refresh_token = create_refresh_token(user.userId)
    
    # Store new refresh token
    refresh_hash = hash_refresh_token(new_refresh_token)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TTL_DAYS)
    
    db_refresh_token = RefreshToken(
        userId=user.userId,
        tokenHash=refresh_hash,
        expiresAt=expires_at
    )
    db.add(db_refresh_token)
    db.commit()
    
    return TokenResponse(
        accessToken=new_access_token,
        refreshToken=new_refresh_token,
        expiresIn=settings.ACCESS_TTL_MIN * 60
    )


@router.post("/logout", response_model=MessageResponse)
def logout(request: RefreshRequest, db: Session = Depends(get_db)):
    """Revoke refresh token (logout)."""
    # Decode refresh token
    payload = decode_token(request.refreshToken)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = int(payload.get("sub"))
    
    # Find and revoke token
    stored_tokens = db.query(RefreshToken).filter(
        RefreshToken.userId == user_id,
        RefreshToken.revoked == False
    ).all()
    
    refresh_hash = hash_refresh_token(request.refreshToken)
    for stored_token in stored_tokens:
        if refresh_hash == stored_token.tokenHash:
            stored_token.revoked = True
            db.commit()
            return MessageResponse(message="Logged out successfully")
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Refresh token not found"
    )


@router.post("/google", response_model=TokenResponse)
def google_login(request: GoogleLoginRequest, db: Session = Depends(get_db)):
    """Authenticate user with Google OAuth token."""
    try:
        # Verify the Google ID token
        idinfo = id_token.verify_oauth2_token(
            request.token, 
            requests.Request(), 
            settings.GOOGLE_CLIENT_ID
        )
        
        # Extract user information from Google token
        google_user_id = idinfo['sub']
        email = idinfo.get('email')
        name = idinfo.get('name', email.split('@')[0])
        email_verified = idinfo.get('email_verified', False)
        
        if not email_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Google email not verified"
            )
        
        # Check if user exists
        user = db.query(User).filter(User.userEmail == email).first()
        
        if user:
            # Update OAuth info if user exists but wasn't created via Google
            if not user.oauthProvider:
                user.oauthProvider = 'google'
                user.oauthId = google_user_id
                db.commit()
            
            # Check if user is active
            if not user.isActive:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account is inactive"
                )
        else:
            # Create new user with Google OAuth
            user = User(
                userName=name,
                userEmail=email,
                oauthProvider='google',
                oauthId=google_user_id,
                isActive=True
            )
            db.add(user)
            db.flush()
            
            # Assign default USER role
            user_role = db.query(Role).filter(Role.roleName == "USER").first()
            if user_role:
                user.roles.append(user_role)
            
            db.commit()
        
        # Build JWT claims
        roles = [role.roleName for role in user.roles]
        apps = [
            {"id": app.appId, "key": app.appKey, "name": app.appName}
            for app in user.applications
        ]
        
        access_token_data = {
            "sub": str(user.userId),
            "email": user.userEmail,
            "name": user.userName,
            "roles": roles,
            "apps": apps
        }
        
        access_token = create_access_token(access_token_data)
        refresh_token = create_refresh_token(user.userId)
        
        # Store hashed refresh token in database
        refresh_hash = hash_refresh_token(refresh_token)
        expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TTL_DAYS)
        
        db_refresh_token = RefreshToken(
            userId=user.userId,
            tokenHash=refresh_hash,
            expiresAt=expires_at
        )
        db.add(db_refresh_token)
        db.commit()
        
        return TokenResponse(
            accessToken=access_token,
            refreshToken=refresh_token,
            expiresIn=settings.ACCESS_TTL_MIN * 60
        )
        
    except ValueError as e:
        # Invalid token
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid Google token: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Google authentication failed: {str(e)}"
        )
