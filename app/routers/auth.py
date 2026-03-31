from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User

router = APIRouter()

@router.post("/login")
async def login(name: str, db: Session = Depends(get_db)):
    """Login by name (simplified for 2-user setup)."""
    user = db.query(User).filter(User.name == name).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(key="auth_token", value=user.token, httponly=True)
    return response

@router.get("/logout")
async def logout():
    """Logout by clearing cookie."""
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie(key="auth_token")
    return response
