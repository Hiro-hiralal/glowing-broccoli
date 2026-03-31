from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Meeting, Todo, ShoppingItem
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

router = APIRouter()

# Setup Jinja2
TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

@router.get("/", response_class=HTMLResponse)
async def dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Main dashboard view."""
    # Next meeting
    next_meeting = db.query(Meeting).filter(
        Meeting.scheduled_at >= datetime.utcnow(),
        Meeting.status != "skipped"
    ).order_by(Meeting.scheduled_at).first()

    # Pending todos
    pending_todos = db.query(Todo).filter(
        Todo.status.in_(["pending", "in_progress"])
    ).order_by(Todo.priority.desc(), Todo.due_date).limit(5).all()

    # Unpurchased shopping items
    shopping = db.query(ShoppingItem).filter(
        ShoppingItem.is_purchased == False
    ).order_by(ShoppingItem.category).all()

    template = env.get_template("dashboard.html")
    return template.render(
        current_user=current_user,
        next_meeting=next_meeting,
        pending_todos=pending_todos,
        shopping_items=shopping
    )
