from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, AgendaItem, Meeting

router = APIRouter(prefix="/agenda", tags=["agenda"])

@router.post("/{meeting_id}")
async def add_agenda_item(
    meeting_id: int,
    title: str,
    description: str = None,
    category: str = "discuss",
    priority: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add an agenda item to a meeting."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    item = AgendaItem(
        meeting_id=meeting_id,
        added_by=current_user.id,
        title=title,
        description=description,
        category=category,
        priority=priority,
        source="web"
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "message": "Agenda item added"}

@router.patch("/{item_id}")
async def update_agenda_item(
    item_id: int,
    title: str = None,
    is_resolved: bool = None,
    resolution: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an agenda item."""
    item = db.query(AgendaItem).filter(AgendaItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Agenda item not found")

    if title:
        item.title = title
    if is_resolved is not None:
        item.is_resolved = is_resolved
    if resolution:
        item.resolution = resolution

    db.commit()
    return {"message": "Agenda item updated"}

@router.delete("/{item_id}")
async def delete_agenda_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an agenda item."""
    item = db.query(AgendaItem).filter(AgendaItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Agenda item not found")

    db.delete(item)
    db.commit()
    return {"message": "Agenda item deleted"}
