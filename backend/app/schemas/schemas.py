from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime


# Application schemas
class AppSchema(BaseModel):
    id: int
    key: str
    name: str
    
    class Config:
        from_attributes = True


# Auth request/response schemas
class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    accessToken: str
    refreshToken: str
    expiresIn: int


class RefreshRequest(BaseModel):
    refreshToken: str


class GoogleLoginRequest(BaseModel):
    token: str  # Google ID token from frontend


# User profile schemas
class UserProfile(BaseModel):
    id: int
    name: str
    email: str
    roles: List[str]
    apps: List[AppSchema]
    
    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    message: str
