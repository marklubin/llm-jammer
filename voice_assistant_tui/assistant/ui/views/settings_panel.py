from textual.app import ComposeResult
from textual.containers import Center, Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Select, Switch, TabbedContent, TabPane

from ...models.config import Config


class SettingsPanel(ModalScreen[Config]):
    """Settings panel with tabbed interface."""

    DEFAULT_CSS = """
    SettingsPanel {
        background: $background 90%;
    }
    
    #settings-container {
        width: 80;
        height: 40;
        background: $panel;
        border: thick $primary;
        padding: 1;
    }
    
    .settings-group {
        margin: 1 0;
        height: auto;
    }
    
    .settings-item {
        margin: 0 0 1 0;
        height: auto;
    }
    
    .settings-label {
        text-style: bold;
        margin-bottom: 0;
    }
    
    .settings-description {
        color: $text-muted;
        margin-bottom: 0;
    }
    
    Input {
        width: 100%;
    }
    
    Select {
        width: 100%;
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

    def __init__(self, config: Config) -> None:
        super().__init__()
        self.config = config.model_copy(deep=True)  # Work with a copy
        self.original_config = config

    def compose(self) -> ComposeResult:
        with Center():
            with Vertical(id="settings-container"):
                with TabbedContent():
                    with TabPane("General", id="general-tab"):
                        yield from self._compose_general_settings()

                    with TabPane("Audio", id="audio-tab"):
                        yield from self._compose_audio_settings()

                    with TabPane("Providers", id="providers-tab"):
                        yield from self._compose_provider_settings()

                    with TabPane("Appearance", id="appearance-tab"):
                        yield from self._compose_appearance_settings()

                with Horizontal(id="button-container"):
                    yield Button("Save", variant="primary", id="save-button")
                    yield Button("Cancel", variant="default", id="cancel-button")

    def _compose_general_settings(self) -> ComposeResult:
        """Compose general settings tab."""
        with VerticalScroll():
            with Vertical(classes="settings-group"):
                yield Label("Profile", classes="settings-label")
                yield Label("Active profile for chat sessions", classes="settings-description")
                yield Input(
                    value=self.config.active_profile,
                    placeholder="default",
                    id="profile-input"
                )

    def _compose_audio_settings(self) -> ComposeResult:
        """Compose audio settings tab."""
        with VerticalScroll():
            with Vertical(classes="settings-group"):
                yield Label("Speech-to-Text Engine", classes="settings-label")
                yield Select(
                    [("whisper", "Whisper.cpp"), ("vosk", "Vosk"), ("mock", "Mock (Testing)")],
                    value=self.config.audio.stt_engine,
                    id="stt-engine-select"
                )

            with Vertical(classes="settings-group"):
                yield Label("Text-to-Speech Engine", classes="settings-label")
                yield Select(
                    [("piper", "Piper"), ("espeak", "eSpeak NG"), ("mock", "Mock (Testing)")],
                    value=self.config.audio.tts_engine,
                    id="tts-engine-select"
                )

            with Vertical(classes="settings-group"):
                yield Label("Sample Rate", classes="settings-label")
                yield Label("Audio recording sample rate in Hz", classes="settings-description")
                yield Input(
                    value=str(self.config.audio.sample_rate),
                    placeholder="16000",
                    id="sample-rate-input"
                )

    def _compose_provider_settings(self) -> ComposeResult:
        """Compose provider settings tab."""
        with VerticalScroll():
            with Vertical(classes="settings-group"):
                yield Label("API Key", classes="settings-label")
                yield Label("OpenAI API key (or use OPENAI_API_KEY env var)", classes="settings-description")
                yield Input(
                    value=self.config.llm.api_key,
                    placeholder="sk-...",
                    password=True,
                    id="api-key-input"
                )

            with Vertical(classes="settings-group"):
                yield Label("API Base URL", classes="settings-label")
                yield Label("Base URL for OpenAI-compatible API", classes="settings-description")
                yield Input(
                    value=self.config.llm.api_base,
                    placeholder="https://api.openai.com/v1",
                    id="api-base-input"
                )

            with Vertical(classes="settings-group"):
                yield Label("Model", classes="settings-label")
                yield Input(
                    value=self.config.llm.model,
                    placeholder="gpt-3.5-turbo",
                    id="model-input"
                )

            with Vertical(classes="settings-group"):
                yield Label("Temperature", classes="settings-label")
                yield Label("Response randomness (0.0 - 2.0)", classes="settings-description")
                yield Input(
                    value=str(self.config.llm.temperature),
                    placeholder="0.7",
                    id="temperature-input"
                )

            with Vertical(classes="settings-group"):
                yield Label("Max Tokens", classes="settings-label")
                yield Input(
                    value=str(self.config.llm.max_tokens),
                    placeholder="2000",
                    id="max-tokens-input"
                )

    def _compose_appearance_settings(self) -> ComposeResult:
        """Compose appearance settings tab."""
        with VerticalScroll():
            with Vertical(classes="settings-group"):
                yield Label("Theme", classes="settings-label")
                yield Select(
                    [("default", "Default"), ("dark", "Dark"), ("light", "Light")],
                    value=self.config.appearance.theme,
                    id="theme-select"
                )

            with Vertical(classes="settings-group"):
                yield Label("Show Timestamps", classes="settings-label")
                yield Label("Display message timestamps in chat", classes="settings-description")
                yield Switch(
                    value=self.config.appearance.show_timestamps,
                    id="timestamps-switch"
                )

            with Vertical(classes="settings-group"):
                yield Label("Compact Mode", classes="settings-label")
                yield Label("Reduce spacing for more content", classes="settings-description")
                yield Switch(
                    value=self.config.appearance.compact_mode,
                    id="compact-switch"
                )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "save-button":
            self._save_settings()
            self.dismiss(self.config)
        elif event.button.id == "cancel-button":
            self.dismiss(self.original_config)

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle input changes."""
        if event.input.id == "profile-input":
            self.config.active_profile = event.value
        elif event.input.id == "api-key-input":
            self.config.llm.api_key = event.value
        elif event.input.id == "api-base-input":
            self.config.llm.api_base = event.value
        elif event.input.id == "model-input":
            self.config.llm.model = event.value
        elif event.input.id == "temperature-input":
            try:
                self.config.llm.temperature = float(event.value)
            except ValueError:
                pass
        elif event.input.id == "max-tokens-input":
            try:
                self.config.llm.max_tokens = int(event.value)
            except ValueError:
                pass
        elif event.input.id == "sample-rate-input":
            try:
                self.config.audio.sample_rate = int(event.value)
            except ValueError:
                pass

    def on_select_changed(self, event: Select.Changed) -> None:
        """Handle select changes."""
        if event.select.id == "stt-engine-select":
            self.config.audio.stt_engine = event.value
        elif event.select.id == "tts-engine-select":
            self.config.audio.tts_engine = event.value
        elif event.select.id == "theme-select":
            self.config.appearance.theme = event.value

    def on_switch_changed(self, event: Switch.Changed) -> None:
        """Handle switch changes."""
        if event.switch.id == "timestamps-switch":
            self.config.appearance.show_timestamps = event.value
        elif event.switch.id == "compact-switch":
            self.config.appearance.compact_mode = event.value

    def _save_settings(self) -> None:
        """Save settings to disk."""
        self.config.save()
