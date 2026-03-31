from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=True)
    token = Column(String, unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    agenda_items = relationship("AgendaItem", back_populates="added_by_user")
    calendar_events = relationship("CalendarEvent", back_populates="created_by_user")

class MeetingType(Base):
    __tablename__ = "meeting_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # finances, life_areas, preparation, schedules, general
    frequency = Column(String, nullable=False)  # weekly, biweekly, monthly, quarterly, yearly, adhoc
    day_of_week = Column(Integer, nullable=True)  # 0=Mon..6=Sun
    day_of_month = Column(Integer, nullable=True)  # 1-28
    month_of_year = Column(Integer, nullable=True)  # 1-12
    default_duration_min = Column(Integer, default=60)
    template_items = Column(JSON, default=list)  # Default agenda items to auto-create
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    meetings = relationship("Meeting", back_populates="meeting_type")

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    meeting_type_id = Column(Integer, ForeignKey("meeting_types.id"), nullable=True)
    title = Column(String, nullable=False)
    scheduled_at = Column(DateTime, nullable=False, index=True)
    duration_min = Column(Integer, default=60)
    status = Column(String, default="upcoming")  # upcoming, in_progress, completed, skipped
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    meeting_type = relationship("MeetingType", back_populates="meetings")
    agenda_items = relationship("AgendaItem", back_populates="meeting", cascade="all, delete-orphan")
    todos = relationship("Todo", back_populates="meeting")

class AgendaItem(Base):
    __tablename__ = "agenda_items"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    added_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, default="discuss")  # discuss, decide, inform, prepare
    priority = Column(Integer, default=0)  # 0=normal, 1=high, 2=urgent
    source = Column(String, default="web")  # web, sms, auto
    is_resolved = Column(Boolean, default=False)
    resolution = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    meeting = relationship("Meeting", back_populates="agenda_items")
    added_by_user = relationship("User", back_populates="agenda_items")

class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=True)
    due_date = Column(DateTime, nullable=True)
    status = Column(String, default="pending")  # pending, in_progress, completed, cancelled
    priority = Column(Integer, default=0)  # 0=normal, 1=high, 2=urgent
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    meeting = relationship("Meeting", back_populates="todos")
    created_by_user = relationship("User", foreign_keys=[created_by])

class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    event_date = Column(DateTime, nullable=False)
    recurrence = Column(String, nullable=True)  # daily, weekly, monthly, yearly, none
    category = Column(String, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    created_by_user = relationship("User", back_populates="calendar_events")

class ShoppingItem(Base):
    __tablename__ = "shopping_items"

    id = Column(Integer, primary_key=True, index=True)
    item = Column(String, nullable=False)
    quantity = Column(String, nullable=True)  # "2", "1 box", etc
    category = Column(String, nullable=True)  # produce, dairy, meat, frozen, pantry, etc
    added_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_purchased = Column(Boolean, default=False)
    purchased_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    added_by_user = relationship("User", foreign_keys=[added_by])
