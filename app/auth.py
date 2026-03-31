from fastapi import HTTPException, Depends, status, Cookie, Header
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import User

async def get_current_user(
    auth_cookie: Optional[str] = Cookie(None),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """Get current user from Bearer token or cookie."""
    token = None

    if auth_cookie:
        token = auth_cookie
    elif authorization and authorization.startswith("Bearer "):
        token = authorization[7:]

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    user = db.query(User).filter(User.token == token).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

    return user
