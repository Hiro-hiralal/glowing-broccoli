"""Generate meeting prep summaries."""

from sqlalchemy.orm import Session
from app.models import Meeting, AgendaItem, Todo

def generate_meeting_prep(meeting: Meeting, db: Session) -> dict:
    """
    Generate a prep summary for a meeting.

    Returns:
    {
        "meeting": Meeting object,
        "agenda_items": [AgendaItem, ...],
        "todos": [Todo, ...],
        "summary": string
    }
    """
    agenda_items = db.query(AgendaItem).filter(
        AgendaItem.meeting_id == meeting.id
    ).order_by(AgendaItem.priority.desc(), AgendaItem.sort_order).all()

    todos = db.query(Todo).filter(
        Todo.meeting_id == meeting.id,
        Todo.status != "completed"
    ).all()

    # Build a readable summary
    summary_parts = []
    summary_parts.append(f"## {meeting.title}")
    summary_parts.append(f"**Scheduled**: {meeting.scheduled_at.strftime('%A, %B %d at %I:%M %p')}")
    summary_parts.append(f"**Duration**: {meeting.duration_min} minutes")

    if agenda_items:
        summary_parts.append("\n### Agenda")
        for item in agenda_items:
            priority_label = {0: "", 1: "🔴 HIGH: ", 2: "🚨 URGENT: "}.get(item.priority, "")
            summary_parts.append(f"- {priority_label}{item.title}")
            if item.description:
                summary_parts.append(f"  {item.description}")

    if todos:
        summary_parts.append("\n### Preparation Tasks")
        for todo in todos:
            summary_parts.append(f"- [ ] {todo.title}")

    return {
        "meeting": meeting,
        "agenda_items": agenda_items,
        "todos": todos,
        "summary": "\n".join(summary_parts)
    }
