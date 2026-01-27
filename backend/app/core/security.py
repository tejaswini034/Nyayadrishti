# backend/app/core/security.py
from datetime import datetime, timedelta, timezone
from typing import Any, Union, Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
import secrets

from app.core.config import settings

# For SHA256 hashing
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

def create_access_token(subject: Union[str, Any], 
                        user_role: str, 
                        user_name: str, 
                        expires_delta: Optional[timedelta] = None, 
                        is_first_login: bool = False) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {
        "exp": expire, 
        "sub": str(subject),
        "role": user_role,
        "name": user_name,
        "is_first_login": is_first_login  # Will be set in auth.py
    }
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

def get_password_hash(password: str) -> str:
     return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against stored hash"""
    if not hashed_password or "$" not in hashed_password:
        return False
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except:
        return False

def generate_random_password(length: int = 8) -> str:
    """Generate random password for first-time login"""
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def get_current_user_from_token(token: str) -> Optional[dict]:
    payload = verify_token(token)
    if not payload:
        return None
    return {
        "username": payload["sub"],
        "role": payload["role"],
        "name": payload["name"],
        "is_first_login": payload.get("is_first_login", False)
    }