import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """A single chat message."""

    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatSession(BaseModel):
    """A chat session with metadata."""

    id: str
    profile: str = "default"
    created: datetime = Field(default_factory=datetime.now)
    messages: list[ChatMessage] = Field(default_factory=list)

    def add_message(self, role: str, content: str) -> None:
        """Add a message to the session."""
        self.messages.append(ChatMessage(role=role, content=content))

    def save(self, base_path: Path | None = None) -> None:
        """Save session to disk."""
        if base_path is None:
            base_path = Path.home() / ".voice-assistant" / "logs"

        # Create directory structure
        session_dir = base_path / self.profile
        session_dir.mkdir(parents=True, exist_ok=True)

        # Save to file
        file_path = session_dir / f"{self.id}.json"
        with open(file_path, "w") as f:
            json.dump(
                self.model_dump(mode="json"),
                f,
                indent=2,
                default=str
            )

    @classmethod
    def load(cls, session_id: str, profile: str = "default", base_path: Path | None = None) -> Optional["ChatSession"]:
        """Load a session from disk."""
        if base_path is None:
            base_path = Path.home() / ".voice-assistant" / "logs"

        file_path = base_path / profile / f"{session_id}.json"

        if not file_path.exists():
            return None

        with open(file_path) as f:
            data = json.load(f)

        return cls(**data)


class HistoryManager:
    """Manages chat history and sessions."""

    def __init__(self, base_path: Path | None = None) -> None:
        self.base_path = base_path or Path.home() / ".voice-assistant" / "logs"
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.current_session: ChatSession | None = None

    def create_session(self, profile: str = "default") -> ChatSession:
        """Create a new chat session."""
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        session = ChatSession(id=session_id, profile=profile)
        self.current_session = session
        return session

    def add_message(self, role: str, content: str) -> None:
        """Add a message to the current session."""
        if not self.current_session:
            self.create_session()

        self.current_session.add_message(role, content)
        self.current_session.save(self.base_path)

    def list_sessions(self, profile: str = "default") -> list[dict[str, str]]:
        """List all sessions for a profile."""
        profile_dir = self.base_path / profile

        if not profile_dir.exists():
            return []

        sessions = []
        for file_path in sorted(profile_dir.glob("*.json"), reverse=True):
            try:
                with open(file_path) as f:
                    data = json.load(f)
                    sessions.append({
                        "id": data["id"],
                        "created": data["created"],
                        "message_count": len(data.get("messages", []))
                    })
            except Exception:
                continue

        return sessions

    def get_session(self, session_id: str, profile: str = "default") -> ChatSession | None:
        """Get a specific session."""
        return ChatSession.load(session_id, profile, self.base_path)
