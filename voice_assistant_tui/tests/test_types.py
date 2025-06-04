import pytest

from assistant.models.types import AppMode


def test_app_mode_values():
    """Test AppMode enum values."""
    assert AppMode.CHAT.value == "CHAT"
    assert AppMode.COMMAND.value == "COMMAND"
    assert AppMode.VOICE_LIVE.value == "VOICE-LIVE"
    assert AppMode.SHELL.value == "SHELL"


def test_app_mode_creation():
    """Test creating AppMode from string values."""
    mode = AppMode("CHAT")
    assert mode == AppMode.CHAT

    mode = AppMode("VOICE-LIVE")
    assert mode == AppMode.VOICE_LIVE


def test_app_mode_invalid():
    """Test that invalid mode raises ValueError."""
    with pytest.raises(ValueError):
        AppMode("INVALID_MODE")

