import logging
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.email import EmailNotConfiguredError, send_password_reset_email
from app.core.security import (
    TOKEN_TYPE_ACCESS,
    TOKEN_TYPE_REFRESH,
    TOKEN_TYPE_RESET,
    create_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.database.session import get_db
from app.models.user import GUEST_PASSWORD_MARKER, User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RefreshRequest,
    ResetPasswordRequest,
    TokenPair,
)
from app.schemas.user import UserCreate, UserRead

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


def _issue_token_pair(user: User) -> TokenPair:
    claims = {"guest": user.guest_session_key} if user.is_guest else None
    return TokenPair(
        access_token=create_token(str(user.id), TOKEN_TYPE_ACCESS, claims),
        refresh_token=create_token(str(user.id), TOKEN_TYPE_REFRESH, claims),
    )


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(body: UserCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == body.email))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        name=body.name,
        email=body.email,
        age=body.age,
        gender=body.gender,
        height=body.height,
        weight=body.weight,
        city=body.city,
        state=body.state,
        hashed_password=hash_password(body.password),
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Registration failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Registration failed") from exc
    return user


@router.post("/login", response_model=TokenPair)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email))
    if user is None or user.is_guest or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is inactive")
    return _issue_token_pair(user)


@router.post("/guest", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
def guest_login(db: Session = Depends(get_db)):
    user = User(
        name="Guest",
        email=f"{uuid4().hex}@guests.deepcare.example.com",
        hashed_password=GUEST_PASSWORD_MARKER,
    )
    try:
        db.add(user)
        db.flush()
        tokens = _issue_token_pair(user)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Guest sign-in failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to start a guest session") from exc
    return tokens


@router.post("/refresh", response_model=TokenPair)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(body.refresh_token, TOKEN_TYPE_REFRESH)
        user_id = int(payload["sub"])
    except (ValueError, KeyError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token") from None
    user = db.get(User, user_id)
    if user is None or not user.is_active or payload.get("guest") != user.guest_session_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")
    return _issue_token_pair(user)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(body: ForgotPasswordRequest, db: Session = Depends(get_db)):
    # Always return success message to avoid email enumeration.
    user = db.scalar(select(User).where(User.email == body.email))
    if user and not user.is_guest:
        try:
            reset_token = create_token(str(user.id), TOKEN_TYPE_RESET)
            send_password_reset_email(user.email, reset_token)
        except EmailNotConfiguredError:
            logger.warning("Password reset requested but SMTP is not configured; skipping email send")
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Server misconfiguration") from exc
    return MessageResponse(message="If an account exists for that email, a reset link has been sent.")


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(body.token, TOKEN_TYPE_RESET)
        user_id = int(payload["sub"])
    except (ValueError, KeyError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token") from None

    user = db.get(User, user_id)
    if user is None or user.is_guest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.hashed_password = hash_password(body.new_password)
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Password reset failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Password reset failed") from exc
    return MessageResponse(message="Password has been reset successfully.")
