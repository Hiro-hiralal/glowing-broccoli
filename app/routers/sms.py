from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.database import get_db
from app.models import User, Meeting, AgendaItem, Todo
from app.services.sms_parser import parse_sms_command

router = APIRouter(prefix="/sms", tags=["sms"])

@router.post("/webhook")
async def sms_webhook(
    From: str = Form(...),
    Body: str = Form(...),
    db: Session = Depends(get_db)
):
    """Receive SMS webhook from Twilio and process commands."""
    # Strip leading +1 for matching
    phone = From.lstrip("+")

    user = db.query(User).filter(User.phone.like(f"%{phone[-10:]}%")).first()
    if not user:
        return {"message": "User not found"}

    command, args = parse_sms_command(Body)

    if command == "agenda":
        # Add to next upcoming meeting
        meeting = db.query(Meeting).filter(
            Meeting.scheduled_at >= datetime.utcnow()
        ).order_by(Meeting.scheduled_at).first()

        if meeting:
            item = AgendaItem(
                meeting_id=meeting.id,
                added_by=user.id,
                title=args.get("text", ""),
                source="sms"
            )
            db.add(item)
            db.commit()
            return {"message": "Agenda item added"}
        else:
            return {"message": "No upcoming meetings"}

    elif command == "todo":
        # Create a standalone todo
        todo = Todo(
            title=args.get("text", ""),
            created_by=user.id
        )
        db.add(todo)
        db.commit()
        return {"message": "Todo created"}

    return {"message": "Unknown command"}
