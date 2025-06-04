from datetime import datetime
from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, DataTable, Input, Label, Static

from ...models.history import ChatSession, HistoryManager


class LogViewer(ModalScreen[None]):
    """Log viewer with session browsing and search."""

    DEFAULT_CSS = """
    LogViewer {
        background: $background 95%;
    }
    
    #log-container {
        width: 90%;
        height: 80%;
        background: $panel;
        border: thick $primary;
        padding: 1;
    }
    
    #session-list {
        width: 30%;
        border-right: solid $primary;
        padding-right: 1;
    }
    
    #message-view {
        width: 70%;
        padding-left: 1;
    }
    
    #search-input {
        dock: top;
        margin-bottom: 1;
        background: $surface;
    }
    
    #session-table {
        height: 1fr;
    }
    
    #message-container {
        height: 1fr;
        background: $surface;
        padding: 1;
    }
    
    .session-message {
        margin-bottom: 1;
        padding: 0 1;
    }
    
    .session-user {
        color: $primary;
        text-align: right;
    }
    
    .session-assistant {
        color: $text;
        text-align: left;
    }
    
    .session-timestamp {
        color: $text-muted;
        text-style: italic;
    }
    
    #button-container {
        dock: bottom;
        height: 3;
        align: center middle;
    }
    
    Button {
        margin: 0 1;
    }
    """

    def __init__(self, history_manager: HistoryManager, profile: str = "default") -> None:
        super().__init__()
        self.history_manager = history_manager
        self.profile = profile
        self.sessions: list[dict] = []
        self.current_session: ChatSession | None = None
        self.search_query = ""

    def compose(self) -> ComposeResult:
        with Vertical(id="log-container"):
            with Horizontal():
                # Session list panel
                with Vertical(id="session-list"):
                    yield Label("Sessions", classes="panel-title")
                    yield DataTable(id="session-table", cursor_type="row")

                # Message view panel
                with Vertical(id="message-view"):
                    yield Label("Messages", classes="panel-title")
                    yield Input(
                        placeholder="search messages...",
                        id="search-input"
                    )
                    yield VerticalScroll(id="message-container")

            with Horizontal(id="button-container"):
                yield Button("Copy", variant="default", id="copy-button")
                yield Button("Export", variant="default", id="export-button")
                yield Button("Close", variant="primary", id="close-button")

    def on_mount(self) -> None:
        """Initialize the log viewer."""
        self._load_sessions()
        self._setup_session_table()

    def _load_sessions(self) -> None:
        """Load available sessions."""
        self.sessions = self.history_manager.list_sessions(self.profile)

    def _setup_session_table(self) -> None:
        """Set up the session table."""
        table = self.query_one("#session-table", DataTable)
        table.add_columns("Date", "Time", "Messages")

        for session in self.sessions:
            try:
                # Parse timestamp
                dt = datetime.fromisoformat(session["created"])
                date_str = dt.strftime("%Y-%m-%d")
                time_str = dt.strftime("%H:%M")

                table.add_row(
                    date_str,
                    time_str,
                    str(session["message_count"]),
                    key=session["id"]
                )
            except Exception:
                continue

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle session selection."""
        if event.row_key:
            self._load_session(str(event.row_key.value))

    def _load_session(self, session_id: str) -> None:
        """Load and display a session."""
        self.current_session = self.history_manager.get_session(session_id, self.profile)

        if not self.current_session:
            return

        # Clear message container
        container = self.query_one("#message-container", VerticalScroll)
        container.remove_children()

        # Add messages
        for msg in self.current_session.messages:
            self._add_message_widget(container, msg)

    def _add_message_widget(self, container: VerticalScroll, message: any) -> None:
        """Add a message widget to the container."""
        # Check if message matches search
        if self.search_query and self.search_query.lower() not in message.content.lower():
            return

        # Create message widget
        timestamp_str = ""
        if hasattr(message, 'timestamp'):
            timestamp_str = message.timestamp.strftime("%H:%M:%S")

        role_class = "session-user" if message.role == "user" else "session-assistant"

        msg_widget = Static(
            f"{timestamp_str} {message.role}: {message.content}",
            classes=f"session-message {role_class}"
        )

        container.mount(msg_widget)

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle search input changes."""
        if event.input.id == "search-input":
            self.search_query = event.value

            # Reload current session with filter
            if self.current_session:
                container = self.query_one("#message-container", VerticalScroll)
                container.remove_children()

                for msg in self.current_session.messages:
                    self._add_message_widget(container, msg)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "close-button":
            self.dismiss()
        elif event.button.id == "copy-button":
            self._copy_selected()
        elif event.button.id == "export-button":
            self._export_session()

    def _copy_selected(self) -> None:
        """Copy selected messages to clipboard."""
        if not self.current_session:
            self.notify("No session selected", severity="warning")
            return

        # Build text from visible messages
        text_parts = []
        for msg in self.current_session.messages:
            if not self.search_query or self.search_query.lower() in msg.content.lower():
                text_parts.append(f"{msg.role}: {msg.content}")

        if text_parts:
            # Copy to clipboard (platform-specific)
            import platform
            import subprocess

            text = "\n\n".join(text_parts)

            try:
                if platform.system() == "Darwin":  # macOS
                    subprocess.run(["pbcopy"], input=text.encode(), check=True)
                elif platform.system() == "Linux":
                    subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode(), check=True)
                else:
                    self.notify("Copy not supported on this platform", severity="warning")
                    return

                self.notify("Copied to clipboard", timeout=2)
            except Exception as e:
                self.notify(f"Copy failed: {e}", severity="error")
        else:
            self.notify("No messages to copy", severity="warning")

    def _export_session(self) -> None:
        """Export current session to file."""
        if not self.current_session:
            self.notify("No session selected", severity="warning")
            return

        # Export to desktop
        export_path = Path.home() / "Desktop" / f"chat_export_{self.current_session.id}.txt"

        try:
            with open(export_path, "w") as f:
                f.write(f"Chat Session: {self.current_session.id}\n")
                f.write(f"Profile: {self.current_session.profile}\n")
                f.write(f"Created: {self.current_session.created}\n")
                f.write("=" * 60 + "\n\n")

                for msg in self.current_session.messages:
                    timestamp_str = ""
                    if hasattr(msg, 'timestamp'):
                        timestamp_str = f"[{msg.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "

                    f.write(f"{timestamp_str}{msg.role.upper()}:\n")
                    f.write(f"{msg.content}\n")
                    f.write("-" * 40 + "\n\n")

            self.notify(f"Exported to {export_path.name}", timeout=3)
        except Exception as e:
            self.notify(f"Export failed: {e}", severity="error")
