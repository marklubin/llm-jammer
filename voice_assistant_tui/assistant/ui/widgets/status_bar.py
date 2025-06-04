from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Label

from ...models.types import AppMode


class StatusBar(Horizontal):
    """Bottom status bar showing mode and key hints."""

    DEFAULT_CSS = """
    StatusBar {
        height: 1;
        background: $surface;
        dock: bottom;
    }
    
    StatusBar Label {
        margin: 0 1;
    }
    
    #mode-indicator {
        color: $accent;
        text-style: bold;
    }
    
    #status-text {
        color: $warning;
        margin: 0 2;
    }
    
    #key-hints {
        dock: right;
        color: $text-muted;
    }
    """

    def __init__(self, mode: AppMode = AppMode.CHAT) -> None:
        super().__init__()
        self._mode = mode
        self._status = ""

    def compose(self) -> ComposeResult:
        yield Label(f"MODE: {self._mode.value}", id="mode-indicator")
        yield Label(self._status, id="status-text")
        yield Label(self._get_key_hints(), id="key-hints")

    def update_mode(self, mode: AppMode) -> None:
        """Update the displayed mode."""
        self._mode = mode
        mode_label = self.query_one("#mode-indicator", Label)
        mode_label.update(f"MODE: {mode.value}")

        hints_label = self.query_one("#key-hints", Label)
        hints_label.update(self._get_key_hints())

    def _get_key_hints(self) -> str:
        """Get context-specific key hints based on current mode."""
        hints = {
            AppMode.CHAT: "esc: command | ctrl+space: voice | enter: send",
            AppMode.COMMAND: "i: chat | v: voice-live | !: shell | ctrl+p: palette",
            AppMode.VOICE_LIVE: "esc: command | space: push-to-talk",
            AppMode.SHELL: "esc: command | ctrl+c: interrupt",
        }
        return hints.get(self._mode, "")

    def update_status(self, status: str) -> None:
        """Update the status text."""
        self._status = status
        status_label = self.query_one("#status-text", Label)
        status_label.update(status)

