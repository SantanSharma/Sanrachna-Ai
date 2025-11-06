import pytest
from app.core.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, decode_token, validate_password_strength
)


class TestPasswordHashing:
    """Test password hashing and verification."""
    
    def test_hash_password(self):
        password = "TestPassword123!"
        hashed = hash_password(password)
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password_correct(self):
        password = "TestPassword123!"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        password = "TestPassword123!"
        hashed = hash_password(password)
        assert verify_password("WrongPassword", hashed) is False


class TestJWTTokens:
    """Test JWT token creation and decoding."""
    
    def test_create_access_token(self):
        data = {"sub": "123", "email": "test@example.com"}
        token = create_access_token(data)
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_decode_access_token(self):
        data = {"sub": "123", "email": "test@example.com", "name": "Test User"}
        token = create_access_token(data)
        decoded = decode_token(token)
        
        assert decoded is not None
        assert decoded["sub"] == "123"
        assert decoded["email"] == "test@example.com"
        assert decoded["name"] == "Test User"
        assert "exp" in decoded
        assert "iat" in decoded
    
    def test_create_refresh_token(self):
        user_id = 123
        token = create_refresh_token(user_id)
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_decode_refresh_token(self):
        user_id = 123
        token = create_refresh_token(user_id)
        decoded = decode_token(token)
        
        assert decoded is not None
        assert decoded["sub"] == str(user_id)
        assert decoded["type"] == "refresh"
        assert "exp" in decoded
        assert "iat" in decoded
    
    def test_decode_invalid_token(self):
        invalid_token = "invalid.token.here"
        decoded = decode_token(invalid_token)
        assert decoded is None


class TestPasswordValidation:
    """Test password strength validation."""
    
    def test_password_too_short(self):
        is_valid, error = validate_password_strength("Short1!")
        assert is_valid is False
        assert "at least 8 characters" in error
    
    def test_password_no_uppercase(self):
        is_valid, error = validate_password_strength("password123!")
        assert is_valid is False
        assert "uppercase" in error.lower()
    
    def test_password_no_lowercase(self):
        is_valid, error = validate_password_strength("PASSWORD123!")
        assert is_valid is False
        assert "lowercase" in error.lower()
    
    def test_password_no_digit_or_special(self):
        is_valid, error = validate_password_strength("PasswordOnly")
        assert is_valid is False
        assert "digit or special" in error.lower()
    
    def test_password_valid_with_digit(self):
        is_valid, error = validate_password_strength("Password123")
        assert is_valid is True
        assert error is None
    
    def test_password_valid_with_special(self):
        is_valid, error = validate_password_strength("Password!")
        assert is_valid is True
        assert error is None
    
    def test_password_valid_complex(self):
        is_valid, error = validate_password_strength("MyP@ssw0rd!")
        assert is_valid is True
        assert error is None
