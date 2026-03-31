from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.auth import get_current_user
from app.models import User, Todo, Meeting
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

router = APIRouter(prefix="/todos", tags=["todos"])

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

@router.get("/", response_class=HTMLResponse)
async def list_todos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all todos."""
    todos = db.query(Todo).order_by(
        Todo.status.asc(),
        Todo.priority.desc(),
        Todo.due_date
    ).all()

    template = env.get_template("todos/list.html")
    return template.render(current_user=current_user, todos=todos)

@router.post("/")
async def create_todo(
    title: str,
    description: str = None,
    assigned_to: int = None,
    meeting_id: int = None,
    due_date: str = None,
    priority: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new todo."""
    todo = Todo(
        title=title,
        description=description,
        assigned_to=assigned_to,
        meeting_id=meeting_id,
        due_date=datetime.fromisoformat(due_date) if due_date else None,
        priority=priority,
        created_by=current_user.id
    )
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return {"id": todo.id, "message": "Todo created"}

@router.patch("/{todo_id}")
async def update_todo(
    todo_id: int,
    title: str = None,
    status: str = None,
    priority: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a todo."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    if title:
        todo.title = title
    if status:
        todo.status = status
    if priority is not None:
        todo.priority = priority

    db.commit()
    return {"message": "Todo updated"}

@router.delete("/{todo_id}")
async def delete_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a todo."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    db.delete(todo)
    db.commit()
    return {"message": "Todo deleted"}
