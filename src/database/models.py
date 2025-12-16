"""
SQLAlchemy database models for JARVIS.
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, JSON
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User profile and settings."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    commands = relationship("CommandHistory", back_populates="user")
    tasks = relationship("Task", back_populates="user")
    moods = relationship("MoodEntry", back_populates="user")
    integrations = relationship("Integration", back_populates="user")


class CommandHistory(Base):
    """Log of all voice commands and responses."""
    __tablename__ = "command_history"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    command_text = Column(Text, nullable=False)
    intent = Column(String(100))
    response_text = Column(Text)
    tool_called = Column(String(100))
    tool_result = Column(Text)
    execution_time_ms = Column(Float)
    success = Column(Boolean, default=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="commands")


class Task(Base):
    """Tasks and reminders."""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    priority = Column(String(20), default="medium")  # low, medium, high
    status = Column(String(20), default="pending")  # pending, in_progress, completed
    due_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)

    # Relationships
    user = relationship("User", back_populates="tasks")


class MoodEntry(Base):
    """Mood tracking and sentiment analysis."""
    __tablename__ = "mood_entries"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    mood_score = Column(Float)  # -1.0 to 1.0
    sentiment = Column(String(20))  # positive, neutral, negative
    notes = Column(Text)
    energy_level = Column(Integer)  # 1-10
    stress_level = Column(Integer)  # 1-10
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="moods")


class Integration(Base):
    """Third-party service integrations (WhatsApp, Calendar, etc.)."""
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_name = Column(String(50), nullable=False)  # whatsapp, calendar, email
    auth_token = Column(Text)  # Encrypted
    refresh_token = Column(Text)  # Encrypted
    token_expiry = Column(DateTime)
    is_active = Column(Boolean, default=True)
    config = Column(JSON)  # Service-specific configuration
    last_sync = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="integrations")


class AppUsage(Base):
    """Track application usage for productivity monitoring."""
    __tablename__ = "app_usage"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    app_name = Column(String(200), nullable=False)
    window_title = Column(String(500))
    duration_seconds = Column(Integer)
    category = Column(String(50))  # productive, neutral, distracting
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)


class Notification(Base):
    """System and user notifications."""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text)
    type = Column(String(50))  # info, warning, error, reminder
    priority = Column(String(20), default="normal")
    is_read = Column(Boolean, default=False)
    action_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class ConversationContext(Base):
    """Store conversation context for multi-turn dialogues."""
    __tablename__ = "conversation_context"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(100), nullable=False, index=True)
    messages = Column(JSON)  # List of {role, content} dicts
    last_updated = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class ScheduledJob(Base):
    """Scheduled tasks and recurring jobs."""
    __tablename__ = "scheduled_jobs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(String(100), unique=True, nullable=False)
    job_type = Column(String(50), nullable=False)
    schedule_type = Column(String(20))  # cron, interval, date
    schedule_value = Column(String(100))
    command = Column(Text)
    is_active = Column(Boolean, default=True)
    last_run = Column(DateTime)
    next_run = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class SystemMetrics(Base):
    """System performance metrics."""
    __tablename__ = "system_metrics"

    id = Column(Integer, primary_key=True)
    cpu_percent = Column(Float)
    memory_percent = Column(Float)
    gpu_percent = Column(Float)
    gpu_memory_mb = Column(Float)
    disk_usage_percent = Column(Float)
    network_sent_mb = Column(Float)
    network_recv_mb = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
