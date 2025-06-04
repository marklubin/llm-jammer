"""Message container widget for individual chat messages."""
from textual.app import ComposeResult
from textual.containers import Container
from textual.widgets import Label, Static


class MessageContainer(Container):
    """Container for individual chat messages with enhanced styling."""

    DEFAULT_CSS = """
    MessageContainer {
        height: auto;
        width: 100%;
        margin: 0 0 1 0;
        padding: 1;
        border: solid $message-border;
        background: $surface-bg;
    }

    MessageContainer.user {
        background: $user-message-bg;
        border: solid $primary-accent;
        margin: 0 0 1 20%;
        width: 75%;
    }

    MessageContainer.ai {
        background: $ai-message-bg;
        border: solid $success-color;
        margin: 0 20% 1 0;
        width: 75%;
    }

    .message-content {
        padding: 1 2;
        margin: 0;
        height: auto;
        overflow: auto;
        word-wrap: break-word;
    }

    .message-user-content {
        background: transparent;
        color: $primary-text;
        text-align: left;
    }

    .message-ai-content {
        background: transparent;
        color: $primary-text;
        text-align: left;
    }

    .message-label {
        text-style: bold;
        margin: 0 0 0 0;
        padding: 0 2;
        color: $muted-text;
        text-style: italic;
        height: 1;
    }
    """

    def __init__(self, content: str, is_user: bool = True, show_label: bool = True) -> None:
        super().__init__()
        self.content = content
        self.is_user = is_user
        self.show_label = show_label

        # Set container classes
        if is_user:
            self.add_class("user")
        else:
            self.add_class("ai")

    def compose(self) -> ComposeResult:
        if self.show_label:
            label_text = "You" if self.is_user else "AI"
            yield Label(label_text, classes="message-label")

        content_classes = "message-content message-user-content" if self.is_user else "message-content message-ai-content"
        yield Static(self.content, classes=content_classes, id="message-content")

    def update_content(self, new_content: str) -> None:
        """Update the message content."""
        self.content = new_content
        content_widget = self.query_one("#message-content", Static)
        content_widget.update(new_content)

    def get_content(self) -> str:
        """Get the current message content."""
        return self.content
