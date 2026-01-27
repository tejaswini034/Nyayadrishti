# backend/app/api/auth.py

from datetime import timedelta
from typing import Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_user_from_token,
)
from app.services.database_service import DatabaseService
from app.models.schemas import (
    Token,
    PasswordChange,
    UserResponse,
)

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    
    # Validate JWT and return the authenticated user.

    token_data = get_current_user_from_token(token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    service = DatabaseService(db)
    user = service.get_user_by_username(token_data["username"])
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "name": user.name,
        "is_first_login": user.is_first_login,
    }


from fastapi.security import OAuth2PasswordRequestForm

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # OAuth2-compatible login endpoint - Accepts form data from Swagger Authorize popup.
    service = DatabaseService(db)

    username = form_data.username.upper()
    password = form_data.password

    user = service.get_user_by_username(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    if not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    access_token = create_access_token(
        subject=user.username,
        user_role=user.role,
        user_name=user.name,
        is_first_login=user.is_first_login,
        expires_delta=timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        user_role=user.role,
        user_name=user.name,
        is_first_login=user.is_first_login,
    )



@router.post("/change-password")
async def change_password(
    payload: PasswordChange,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    service = DatabaseService(db)
    user = service.get_user_by_username(current_user["username"])

    if not verify_password(
        payload.current_password, user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect current password",
        )

    new_hash = get_password_hash(payload.new_password)
    service.update_user_password(user.username, new_hash)

    user.is_first_login = False
    db.commit()

    return {"message": "Password updated successfully"}


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    return UserResponse(
        username=current_user["username"],
        role=current_user["role"],
        name=current_user["name"],
        is_first_login=current_user["is_first_login"],
    )

@router.post("/admin-reset-password")
async def admin_reset_password(
    username: str,
    db: Session = Depends(get_db),
):
    service = DatabaseService(db)
    user = service.get_user_by_username(username.upper())
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.password_hash = get_password_hash("judge123")
    user.is_first_login = True
    db.commit()

    return {
        "message": "Password reset to default",
        "username": user.username,
        "is_first_login": True
    }


@router.post("/logout")
async def logout():
    #Stateless logout. Client discards token.
    return {"message": "Logged out successfully"}

# For public pages
async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    try:
        return await get_current_user(token, db)
    except HTTPException:
        return None
