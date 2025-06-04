from enum import Enum


class AppMode(Enum):
    """Application interaction modes."""

    CHAT = "CHAT"
    COMMAND = "COMMAND"
    VOICE_LIVE = "VOICE-LIVE"
    SHELL = "SHELL"


# ModeType = Literal["CHAT", "COMMAND", "VOICE-LIVE", "SHELL"]  # Unused type alias

