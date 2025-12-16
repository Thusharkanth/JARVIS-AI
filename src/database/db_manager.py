"""
Database manager for JARVIS.
Handles SQLite connections, sessions, and CRUD operations.
"""
import os
from contextlib import contextmanager
from typing import Optional, List, Any
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from .models import Base, User, CommandHistory, Task, MoodEntry, Integration


class DatabaseManager:
    """Manages database connections and operations."""

    def __init__(self, db_path: str, echo: bool = False):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
            echo: Enable SQL query logging
        """
        self.db_path = db_path
        self.echo = echo

        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # Create engine
        self.engine = create_engine(
            f"sqlite:///{db_path}",
            echo=echo,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        # Enable foreign keys for SQLite
        @event.listens_for(self.engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

        # Initialize database
        self.init_db()

    def init_db(self) -> None:
        """Create all tables if they don't exist."""
        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def get_session(self) -> Session:
        """
        Context manager for database sessions.

        Yields:
            SQLAlchemy session

        Example:
            with db.get_session() as session:
                user = session.query(User).first()
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    # ==================== User Operations ====================

    def create_user(self, username: str) -> User:
        """Create a new user."""
        with self.get_session() as session:
            user = User(username=username)
            session.add(user)
            session.flush()
            session.refresh(user)
            return user

    def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        with self.get_session() as session:
            return session.query(User).filter(User.id == user_id).first()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        with self.get_session() as session:
            return session.query(User).filter(User.username == username).first()

    # ==================== Command History ====================

    def log_command(
        self,
        user_id: int,
        command_text: str,
        intent: str = None,
        response_text: str = None,
        tool_called: str = None,
        tool_result: str = None,
        execution_time_ms: float = None,
        success: bool = True,
    ) -> CommandHistory:
        """Log a voice command execution."""
        with self.get_session() as session:
            cmd = CommandHistory(
                user_id=user_id,
                command_text=command_text,
                intent=intent,
                response_text=response_text,
                tool_called=tool_called,
                tool_result=tool_result,
                execution_time_ms=execution_time_ms,
                success=success,
            )
            session.add(cmd)
            session.flush()
            session.refresh(cmd)
            return cmd

    def get_recent_commands(
        self, user_id: int, limit: int = 10
    ) -> List[CommandHistory]:
        """Get recent command history."""
        with self.get_session() as session:
            return (
                session.query(CommandHistory)
                .filter(CommandHistory.user_id == user_id)
                .order_by(CommandHistory.timestamp.desc())
                .limit(limit)
                .all()
            )

    # ==================== Task Operations ====================

    def create_task(
        self,
        user_id: int,
        title: str,
        description: str = None,
        priority: str = "medium",
        due_date=None,
    ) -> Task:
        """Create a new task."""
        with self.get_session() as session:
            task = Task(
                user_id=user_id,
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
            )
            session.add(task)
            session.flush()
            session.refresh(task)
            return task

    def get_tasks(
        self, user_id: int, status: str = None, priority: str = None
    ) -> List[Task]:
        """Get tasks with optional filters."""
        with self.get_session() as session:
            query = session.query(Task).filter(Task.user_id == user_id)

            if status:
                query = query.filter(Task.status == status)
            if priority:
                query = query.filter(Task.priority == priority)

            return query.order_by(Task.created_at.desc()).all()

    def update_task_status(self, task_id: int, status: str) -> bool:
        """Update task status."""
        with self.get_session() as session:
            task = session.query(Task).filter(Task.id == task_id).first()
            if task:
                task.status = status
                if status == "completed":
                    from datetime import datetime
                    task.completed_at = datetime.utcnow()
                return True
            return False

    # ==================== Mood Tracking ====================

    def log_mood(
        self,
        user_id: int,
        mood_score: float,
        sentiment: str,
        notes: str = None,
        energy_level: int = None,
        stress_level: int = None,
    ) -> MoodEntry:
        """Log a mood entry."""
        with self.get_session() as session:
            mood = MoodEntry(
                user_id=user_id,
                mood_score=mood_score,
                sentiment=sentiment,
                notes=notes,
                energy_level=energy_level,
                stress_level=stress_level,
            )
            session.add(mood)
            session.flush()
            session.refresh(mood)
            return mood

    def get_recent_moods(self, user_id: int, limit: int = 7) -> List[MoodEntry]:
        """Get recent mood entries."""
        with self.get_session() as session:
            return (
                session.query(MoodEntry)
                .filter(MoodEntry.user_id == user_id)
                .order_by(MoodEntry.timestamp.desc())
                .limit(limit)
                .all()
            )

    # ==================== Integrations ====================

    def save_integration(
        self,
        user_id: int,
        service_name: str,
        auth_token: str = None,
        config: dict = None,
    ) -> Integration:
        """Save or update integration credentials."""
        with self.get_session() as session:
            # Check if integration exists
            integration = (
                session.query(Integration)
                .filter(
                    Integration.user_id == user_id,
                    Integration.service_name == service_name,
                )
                .first()
            )

            if integration:
                # Update existing
                if auth_token:
                    integration.auth_token = auth_token
                if config:
                    integration.config = config
                integration.is_active = True
            else:
                # Create new
                integration = Integration(
                    user_id=user_id,
                    service_name=service_name,
                    auth_token=auth_token,
                    config=config,
                )
                session.add(integration)

            session.flush()
            session.refresh(integration)
            return integration

    def get_integration(
        self, user_id: int, service_name: str
    ) -> Optional[Integration]:
        """Get integration by service name."""
        with self.get_session() as session:
            return (
                session.query(Integration)
                .filter(
                    Integration.user_id == user_id,
                    Integration.service_name == service_name,
                )
                .first()
            )

    # ==================== Utility Methods ====================

    def execute_raw_sql(self, sql: str) -> Any:
        """Execute raw SQL query (use with caution)."""
        with self.get_session() as session:
            return session.execute(sql)

    def close(self) -> None:
        """Close database connection."""
        self.engine.dispose()
