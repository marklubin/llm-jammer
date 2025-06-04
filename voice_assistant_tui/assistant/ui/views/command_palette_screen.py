from textual.app import ComposeResult
from textual.containers import Center, Middle
from textual.screen import ModalScreen

from ..widgets.command_palette import CommandPalette


class CommandPaletteScreen(ModalScreen[None]):
    """Modal screen for the command palette."""

    DEFAULT_CSS = """
    CommandPaletteScreen {
        background: $background 50%;
    }
    """

    def __init__(self, command_palette: CommandPalette) -> None:
        super().__init__()
        self.command_palette = command_palette

    def compose(self) -> ComposeResult:
        with Center(), Middle():
            yield self.command_palette
