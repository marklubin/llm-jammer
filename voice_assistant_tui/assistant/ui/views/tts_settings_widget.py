"""TTS settings widget for voice configuration."""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.message import Message
from textual.widgets import Button, Label, Select, Static, Switch

from ...models.local_tts import VoiceProfile


class VoicePreviewWidget(Static):
    """Widget for previewing and testing voices."""

    DEFAULT_CSS = """
    VoicePreviewWidget {
        height: 4;
        background: $surface;
        border: solid $surface-border;
        padding: 1;
    }

    .voice-info {
        color: $text-muted;
    }
    """

    def __init__(self, voice: VoiceProfile) -> None:
        super().__init__()
        self.voice = voice

    def compose(self) -> ComposeResult:
        yield Label(f"🎤 {self.voice.name}", id="voice-name")
        yield Label(
            f"{self.voice.description} | {self.voice.language} | {self.voice.gender}",
            classes="voice-info"
        )


class TTSSettingsWidget(Vertical):
    """TTS settings widget for the settings panel."""

    DEFAULT_CSS = """
    TTSSettingsWidget {
        height: auto;
    }

    .tts-setting-group {
        margin: 1 0;
        padding: 1;
        background: $surface;
        border: solid $surface-border;
    }

    .tts-label {
        text-style: bold;
        margin-bottom: 0;
    }

    .tts-description {
        color: $text-muted;
        margin: 0 0 1 0;
    }

    #voice-preview {
        margin: 1 0;
    }

    .button-row {
        margin: 1 0;
        height: 3;
    }

    .button-row Button {
        margin: 0 1 0 0;
    }
    """

    class VoiceChanged(Message):
        """Voice selection changed."""
        def __init__(self, voice_id: str) -> None:
            self.voice_id = voice_id
            super().__init__()

    class AutoTTSChanged(Message):
        """Auto-TTS setting changed."""
        def __init__(self, enabled: bool) -> None:
            self.enabled = enabled
            super().__init__()

    def __init__(self, tts_manager=None) -> None:
        super().__init__()
        self.tts_manager = tts_manager
        self.available_voices = []
        self.current_voice = None

    def on_mount(self) -> None:
        """Load available voices when mounted."""
        if self.tts_manager:
            self.available_voices = self.tts_manager.get_available_voices()
            self.current_voice = self.tts_manager.get_current_voice()
            self._update_voice_select()
            self._update_voice_preview()

    def compose(self) -> ComposeResult:
        with VerticalScroll():
            # Voice Selection
            with Vertical(classes="tts-setting-group"):
                yield Label("Voice Selection", classes="tts-label")
                yield Label("Choose the voice for text-to-speech", classes="tts-description")

                # Voice select will be populated on mount
                voice_options = [("default", "System Default")]
                yield Select(
                    voice_options,
                    value="default",
                    id="voice-select"
                )

                yield VoicePreviewWidget(
                    VoiceProfile(
                        id="default",
                        name="System Default",
                        engine="pyttsx3",
                        engine_id="",
                        description="Default system voice"
                    ),
                    id="voice-preview"
                )

            # Auto-TTS Settings
            with Vertical(classes="tts-setting-group"):
                yield Label("Auto-TTS Settings", classes="tts-label")
                yield Label("Automatically speak LLM responses as they stream", classes="tts-description")

                with Horizontal():
                    yield Switch(
                        value=self.tts_manager.is_auto_tts_enabled() if self.tts_manager else False,
                        id="auto-tts-switch"
                    )
                    yield Label("Enable Auto-TTS", id="auto-tts-label")

            # Voice Testing
            with Vertical(classes="tts-setting-group"):
                yield Label("Test Voice", classes="tts-label")
                yield Label("Test the selected voice with sample text", classes="tts-description")

                with Horizontal(classes="button-row"):
                    yield Button("Test Voice", variant="primary", id="test-voice-btn")
                    yield Button("Stop", variant="default", id="stop-voice-btn")

            # Custom Voice Import
            with Vertical(classes="tts-setting-group"):
                yield Label("Custom Voice", classes="tts-label")
                yield Label("Import your own voice file for voice cloning", classes="tts-description")

                with Horizontal(classes="button-row"):
                    yield Button("Import Voice File", variant="default", id="import-voice-btn")
                    yield Label("", id="import-status")

    def _update_voice_select(self) -> None:
        """Update voice select options."""
        if not self.available_voices:
            return

        voice_select = self.query_one("#voice-select", Select)

        # Group voices by engine
        grouped_voices = {}
        for voice in self.available_voices:
            engine = voice.engine
            if engine not in grouped_voices:
                grouped_voices[engine] = []
            grouped_voices[engine].append(voice)

        # Build options
        options = []
        for engine, voices in grouped_voices.items():
            # Add engine header (shown but not selectable in UI)
            for voice in voices:
                display_name = f"{voice.name} ({engine})"
                options.append((voice.id, display_name))

        # Update select widget
        voice_select._options = options
        if self.current_voice:
            voice_select.value = self.current_voice.id

    def _update_voice_preview(self) -> None:
        """Update voice preview widget."""
        if not self.current_voice:
            return

        # Remove old preview
        old_preview = self.query_one("#voice-preview", VoicePreviewWidget)
        old_preview.remove()

        # Add new preview
        voice_group = list(self.query(".tts-setting-group").results())[0]
        new_preview = VoicePreviewWidget(self.current_voice, id="voice-preview")
        voice_group.mount(new_preview)

    def on_select_changed(self, event: Select.Changed) -> None:
        """Handle voice selection change."""
        if event.select.id == "voice-select":
            voice_id = event.value

            # Find the selected voice
            for voice in self.available_voices:
                if voice.id == voice_id:
                    self.current_voice = voice
                    self._update_voice_preview()

                    # Notify parent
                    self.post_message(self.VoiceChanged(voice_id))
                    break

    def on_switch_changed(self, event: Switch.Changed) -> None:
        """Handle switch changes."""
        if event.switch.id == "auto-tts-switch":
            # Update label
            label = self.query_one("#auto-tts-label", Label)
            label.update("Enable Auto-TTS" if event.value else "Enable Auto-TTS")

            # Notify parent
            self.post_message(self.AutoTTSChanged(event.value))

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "test-voice-btn":
            await self._test_voice()
        elif event.button.id == "stop-voice-btn":
            self._stop_voice()
        elif event.button.id == "import-voice-btn":
            self._import_voice()

    async def _test_voice(self) -> None:
        """Test the selected voice."""
        if not self.tts_manager or not self.current_voice:
            return

        test_text = "Hello! This is a test of the text to speech system. How does this voice sound?"

        try:
            # Temporarily enable TTS for testing
            was_enabled = self.tts_manager.is_enabled
            self.tts_manager.is_enabled = True

            await self.tts_manager.speak(test_text, self.current_voice.id)

            # Restore previous state
            self.tts_manager.is_enabled = was_enabled

        except Exception as e:
            status = self.query_one("#import-status", Label)
            status.update(f"Error: {e!s}")

    def _stop_voice(self) -> None:
        """Stop any current speech."""
        if self.tts_manager:
            self.tts_manager.stop()

    def _import_voice(self) -> None:
        """Import a custom voice file."""
        # In a real implementation, this would open a file dialog
        # For now, just show a message
        status = self.query_one("#import-status", Label)
        status.update("Voice import requires file dialog (not implemented in TUI)")

        # Example of how it would work:
        # voice_file = Path("/path/to/voice.wav")
        # if voice_file.exists():
        #     profile = self.tts_manager.add_custom_voice(
        #         voice_file,
        #         "My Custom Voice",
        #         "Custom voice from recording"
        #     )
        #     self.available_voices.append(profile)
        #     self._update_voice_select()
