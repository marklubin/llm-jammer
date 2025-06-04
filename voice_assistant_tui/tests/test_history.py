import tempfile
from datetime import datetime
from pathlib import Path

from assistant.models.history import ChatMessage, ChatSession, HistoryManager


def test_chat_message_creation():
    """Test creating a chat message."""
    msg = ChatMessage(role="user", content="Hello, assistant!")
    assert msg.role == "user"
    assert msg.content == "Hello, assistant!"
    assert isinstance(msg.timestamp, datetime)


def test_chat_session_creation():
    """Test creating a chat session."""
    session = ChatSession(id="test123", profile="test")
    assert session.id == "test123"
    assert session.profile == "test"
    assert isinstance(session.created, datetime)
    assert len(session.messages) == 0


def test_chat_session_add_message():
    """Test adding messages to a session."""
    session = ChatSession(id="test123")

    session.add_message("user", "Hello!")
    session.add_message("assistant", "Hi there!")

    assert len(session.messages) == 2
    assert session.messages[0].role == "user"
    assert session.messages[0].content == "Hello!"
    assert session.messages[1].role == "assistant"
    assert session.messages[1].content == "Hi there!"


def test_chat_session_save_and_load():
    """Test saving and loading a chat session."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base_path = Path(tmpdir)

        # Create and save session
        session = ChatSession(id="test123", profile="testuser")
        session.add_message("user", "Test message")
        session.save(base_path)

        # Verify file was created
        expected_file = base_path / "testuser" / "test123.json"
        assert expected_file.exists()

        # Load session
        loaded_session = ChatSession.load("test123", "testuser", base_path)
        assert loaded_session is not None
        assert loaded_session.id == "test123"
        assert loaded_session.profile == "testuser"
        assert len(loaded_session.messages) == 1
        assert loaded_session.messages[0].content == "Test message"


def test_chat_session_load_nonexistent():
    """Test loading a non-existent session returns None."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base_path = Path(tmpdir)
        session = ChatSession.load("nonexistent", "test", base_path)
        assert session is None


def test_history_manager_create_session():
    """Test creating a session with history manager."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = HistoryManager(Path(tmpdir))
        session = manager.create_session("testprofile")

        assert session.profile == "testprofile"
        assert manager.current_session == session
        # Session ID should be timestamp-based
        assert len(session.id) == 15  # YYYYMMDD_HHMMSS format


def test_history_manager_add_message():
    """Test adding messages through history manager."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = HistoryManager(Path(tmpdir))

        # Should auto-create session if none exists
        manager.add_message("user", "Hello world")

        assert manager.current_session is not None
        assert len(manager.current_session.messages) == 1

        # Verify persistence
        session_files = list((Path(tmpdir) / "default").glob("*.json"))
        assert len(session_files) == 1


def test_history_manager_list_sessions():
    """Test listing sessions for a profile."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = HistoryManager(Path(tmpdir))

        # Create multiple sessions
        session1 = manager.create_session("testprofile")
        manager.add_message("user", "Message 1")

        session2 = ChatSession(id="20240101_120000", profile="testprofile")
        session2.add_message("user", "Message 2")
        session2.add_message("assistant", "Response 2")
        session2.save(Path(tmpdir))

        # List sessions
        sessions = manager.list_sessions("testprofile")

        assert len(sessions) == 2
        # Should be sorted by date, newest first
        assert sessions[0]["id"] == session1.id
        assert sessions[0]["message_count"] == 1
        assert sessions[1]["id"] == "20240101_120000"
        assert sessions[1]["message_count"] == 2


def test_history_manager_get_session():
    """Test retrieving a specific session."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = HistoryManager(Path(tmpdir))

        # Create and save a session
        session = ChatSession(id="test123", profile="testprofile")
        session.add_message("user", "Test")
        session.save(Path(tmpdir))

        # Retrieve it
        retrieved = manager.get_session("test123", "testprofile")

        assert retrieved is not None
        assert retrieved.id == "test123"
        assert len(retrieved.messages) == 1

