from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Meeting, MeetingType, AgendaItem
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

router = APIRouter(prefix="/meetings", tags=["meetings"])

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

@router.get("/", response_class=HTMLResponse)
async def list_meetings(
    current_user: User = Depends(get_current_user),
    status: str = Query(None),
    db: Session = Depends(get_db)
):
    """List all meetings, optionally filtered by status."""
    query = db.query(Meeting).order_by(Meeting.scheduled_at)
    if status:
        query = query.filter(Meeting.status == status)
    meetings = query.all()

    template = env.get_template("meetings/list.html")
    return template.render(current_user=current_user, meetings=meetings)

@router.get("/{meeting_id}", response_class=HTMLResponse)
async def view_meeting(
    meeting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """View a single meeting with agenda items."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    agenda = db.query(AgendaItem).filter(
        AgendaItem.meeting_id == meeting_id
    ).order_by(AgendaItem.priority.desc(), AgendaItem.sort_order).all()

    template = env.get_template("meetings/detail.html")
    return template.render(
        current_user=current_user,
        meeting=meeting,
        agenda_items=agenda
    )

@router.post("/")
async def create_meeting(
    title: str,
    scheduled_at: str,
    meeting_type_id: int = None,
    duration_min: int = 60,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new meeting."""
    meeting = Meeting(
        title=title,
        scheduled_at=datetime.fromisoformat(scheduled_at),
        meeting_type_id=meeting_type_id,
        duration_min=duration_min
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return {"id": meeting.id, "message": "Meeting created"}

@router.patch("/{meeting_id}")
async def update_meeting(
    meeting_id: int,
    title: str = None,
    status: str = None,
    notes: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a meeting."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    if title:
        meeting.title = title
    if status:
        meeting.status = status
    if notes:
        meeting.notes = notes

    db.commit()
    return {"message": "Meeting updated"}
