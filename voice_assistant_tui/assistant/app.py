import asyncio
from pathlib import Path
from typing import ClassVar

from textual import events
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.widgets import Input, Label

from .models.config import Config
from .models.history import HistoryManager
from .models.llm_client import LLMClient
from .models.local_audio import (
    LocalAudioRecorder,
    LocalVoiceInputHandler,
    MockLocalAudioRecorder,
    MockLocalVoiceInputHandler,
)
from .models.local_stt import LocalSTTEngine, MockLocalSTTEngine
from .models.themes import ThemeManager
from .models.tts import TTSManager
from .models.types import AppMode
from .ui.views.chat_view import ChatView
from .ui.views.command_palette_screen import CommandPaletteScreen
from .ui.views.log_viewer import LogViewer
from .ui.views.settings_panel import SettingsPanel
from .ui.views.voice_workflow_panel import VoiceRecordingIndicator, VoiceWorkflowManager
from .ui.widgets.command_palette import CommandPalette
from .ui.widgets.status_bar import StatusBar


class VoiceAssistantApp(App):
    """Main TUI application for the voice assistant."""

    CSS = ""  # Will be dynamically set from theme

    BINDINGS: ClassVar[list[Binding]] = [
        Binding("escape", "switch_mode('COMMAND')", "Command Mode", show=False),
        Binding("i", "switch_mode('CHAT')", "Chat Mode", show=False),
        Binding("v", "switch_mode('VOICE-LIVE')", "Voice Mode", show=False),
        Binding("!", "switch_mode('SHELL')", "Shell Mode", show=False),
        Binding("ctrl+p", "command_palette", "Command Palette", show=False),
        Binding("ctrl+space", "toggle_voice", "Toggle Voice", show=False),
        Binding("space", "push_to_talk", "Push to Talk", show=False),
        Binding("shift+shift", "enhanced_voice_input", "Enhanced Voice Input", show=False),
        Binding("f3", "open_logs", "Logs", show=False),
        Binding("f4", "open_settings", "Settings", show=False),
        Binding("ctrl+c", "quit", "Quit", show=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.mode = AppMode.CHAT
        self.config = Config.load()

        # Initialize theme system
        self.theme_manager = ThemeManager(self.config)
        self._apply_theme()

        self.llm_client: LLMClient | None = None
        self._init_llm_client()
        self.history_manager = HistoryManager()
        self.history_manager.create_session(self.config.active_profile)
        self._init_audio_components()
        self.chat_view = ChatView()
        self.status_bar = StatusBar(self.mode)
        self.command_palette = self._create_command_palette()

        # Enhanced voice input state
        self._shift_pressed_count = 0
        self._last_shift_time = 0

    def compose(self) -> ComposeResult:
        yield Container(
            self.voice_indicator,
            self.chat_view,
            id="main-container"
        )
        yield self.status_bar

    async def on_mount(self) -> None:
        """Initialize the app when mounted."""
        self.title = "voice assistant"
        self.sub_title = f"mode: {self.mode.value.lower()}"
        # Force focus on input
        await self.chat_view.focus_input()
        self.notify("App ready - type in the input box below")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission in chat mode."""
        # Debug: Always handle input regardless of mode for now
        self.notify(f"Input received: '{event.value}' in mode {self.mode.value}")
        
        if not event.value.strip():
            return

        # Check for commands
        if event.value.startswith("/"):
            await self._handle_command(event.value)
            self.chat_view.clear_input()
            return

        # Add user message
        self.chat_view.add_message(event.value, is_user=True)
        self.history_manager.add_message("user", event.value)
        self.chat_view.clear_input()

        # Handle chat message
        await self._handle_chat_message(event.value)

    async def send_message(self, message: str) -> None:
        """Send a message (used by voice workflow)."""
        if not message.strip():
            return

        # Add user message
        self.chat_view.add_message(message, is_user=True)
        self.history_manager.add_message("user", message)

        # Handle chat message
        await self._handle_chat_message(message)

    async def _handle_chat_message(self, message: str) -> None:
        """Process a chat message with LLM."""
        if not self.llm_client:
            self.chat_view.add_message("LLM client not configured. Please check your API key.", is_user=False)
            return

        # Show streaming indicator
        self.chat_view.add_message("...", is_user=False)

        # Stream response from LLM
        response_parts = []
        try:
            async for chunk in self.llm_client.send_message(message):
                response_parts.append(chunk)
                # Update the last message with accumulated response
                full_response = "".join(response_parts)
                self.chat_view.update_last_message(full_response)

                # Process streaming text for auto-TTS
                if self.tts_manager and self.tts_manager.is_enabled and self.tts_manager.is_auto_tts_enabled():
                    self.tts_manager.process_streaming_text(chunk, is_final=False)

            # Save to history once complete
            if response_parts:
                final_response = "".join(response_parts)
                self.history_manager.add_message("assistant", final_response)

                # Process final text for TTS if auto-TTS is enabled
                if self.tts_manager and self.tts_manager.is_enabled:
                    if self.tts_manager.is_auto_tts_enabled():
                        # For auto-TTS, process as final streaming text
                        self.tts_manager.process_streaming_text("", is_final=True)
                    else:
                        # For manual TTS, speak the complete response
                        asyncio.create_task(self.tts_manager.speak(final_response))
        except Exception as e:
            error_msg = f"Error: {e!s}"
            self.chat_view.update_last_message(error_msg)
            self.history_manager.add_message("assistant", error_msg)

    def action_switch_mode(self, mode_name: str) -> None:
        """Switch between different application modes."""
        try:
            new_mode = AppMode(mode_name)
            if new_mode == self.mode:
                return

            self.mode = new_mode
            self.status_bar.update_mode(new_mode)
            self.sub_title = f"mode: {new_mode.value.lower()}"

            # Handle mode-specific setup
            if new_mode == AppMode.CHAT:
                self.chat_view.focus_input()
            elif new_mode == AppMode.COMMAND:
                # In command mode, remove focus from input
                self.set_focus(None)

            # Log mode switch
            self.notify(f"switched to {new_mode.value} mode", timeout=2)

        except ValueError:
            self.notify(f"invalid mode: {mode_name}", severity="error")

    def action_command_palette(self) -> None:
        """Open the command palette."""
        self.push_screen(CommandPaletteScreen(self.command_palette))

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

    def _init_llm_client(self) -> None:
        """Initialize the LLM client."""
        try:
            self.llm_client = LLMClient(self.config.llm)
        except Exception as e:
            self.notify(f"No API key configured, using mock responses", severity="warning")
            # Use mock client for demo
            from .models.llm_client import MockLLMClient
            self.llm_client = MockLLMClient()

    def _create_command_palette(self) -> CommandPalette:
        """Create and populate the command palette."""
        palette = CommandPalette()

        # Add commands
        palette.add_command(
            "Switch to Chat Mode",
            "Enter chat mode for conversation",
            lambda: self.action_switch_mode("CHAT"),
            "Modes"
        )
        palette.add_command(
            "Switch to Dark Theme",
            "Use dark cyberpunk theme",
            lambda: self._quick_theme_switch("cyberpunk"),
            "Appearance"
        )
        palette.add_command(
            "Switch to Light Theme", 
            "Use light default theme",
            lambda: self._quick_theme_switch("default"),
            "Appearance"
        )
        palette.add_command(
            "Switch to Command Mode",
            "Enter command mode for navigation",
            lambda: self.action_switch_mode("COMMAND"),
            "Modes"
        )
        palette.add_command(
            "Switch to Voice Mode",
            "Enter voice-live mode for voice interaction",
            lambda: self.action_switch_mode("VOICE-LIVE"),
            "Modes"
        )
        palette.add_command(
            "Switch to Shell Mode",
            "Enter shell mode for terminal commands",
            lambda: self.action_switch_mode("SHELL"),
            "Modes"
        )

        # Add settings
        palette.add_command(
            "Open Settings",
            "Configure application settings",
            self._open_settings,
            "Settings"
        )
        palette.add_command(
            "Change Theme",
            "Switch between light and dark themes",
            lambda: self.notify("Theme switching not yet implemented"),
            "Settings"
        )

        # Add tools
        palette.add_command(
            "View Logs",
            "Browse chat history logs",
            self._open_logs,
            "Tools"
        )
        palette.add_command(
            "Clear Chat",
            "Clear current chat history",
            self._clear_chat,
            "Tools"
        )
        palette.add_command(
            "New Session",
            "Start a new chat session",
            self._new_session,
            "Tools"
        )

        # Add help
        palette.add_command(
            "Show Keyboard Shortcuts",
            "Display all keyboard shortcuts",
            lambda: self.notify("Esc: Command | i: Chat | v: Voice | !: Shell | Ctrl+P: Palette"),
            "Help"
        )
        palette.add_command(
            "About",
            "About Voice Assistant TUI",
            lambda: self.notify("Voice Assistant TUI v0.1.0 - A terminal AI assistant"),
            "Help"
        )

        # Add theme switching commands
        for theme_name, description in self.theme_manager.get_available_themes().items():
            palette.add_command(
                f"Theme: {theme_name.title()}",
                f"Switch to {description}",
                lambda name=theme_name: self._switch_theme(name),
                "Themes"
            )

        return palette
    
    def _quick_theme_switch(self, theme_name: str) -> None:
        """Quick theme switching function."""
        try:
            if theme_name == "default":
                # Use current light theme
                self.theme_manager.apply_theme(self.theme_manager.get_default_theme())
                self._apply_theme()
            elif theme_name == "cyberpunk":
                # Load cyberpunk theme
                theme_path = Path("themes/examples/cyberpunk.json")
                if theme_path.exists():
                    theme = self.theme_manager.load_theme_from_file(theme_path)
                    if theme:
                        self.theme_manager.apply_theme(theme)
                        self._apply_theme()
            self.notify(f"Switched to {theme_name} theme")
        except Exception as e:
            self.notify(f"Error switching theme: {e}", severity="error")

    def _clear_chat(self) -> None:
        """Clear the current chat."""
        # Clear UI
        container = self.chat_view.query_one("#chat-container")
        container.remove_children()
        container.mount(Label("chat cleared. start a new conversation.", classes="message message-ai"))

        # Clear LLM history
        if self.llm_client:
            self.llm_client.clear_history()

        self.notify("Chat cleared", timeout=2)

    def _new_session(self) -> None:
        """Start a new chat session."""
        # Create new session
        self.history_manager.create_session(self.config.active_profile)

        # Clear chat
        self._clear_chat()

        self.notify("Started new session", timeout=2)

    def _init_audio_components(self) -> None:
        """Initialize local audio components."""
        try:
            # Initialize local audio recorder (no system dependencies)
            self.local_audio_recorder = LocalAudioRecorder(
                sample_rate=self.config.audio.sample_rate
            )
            self.voice_handler = LocalVoiceInputHandler(self.local_audio_recorder)

            # Initialize local STT engine
            self.local_stt_engine = LocalSTTEngine(
                model_size="small"  # Good balance of speed/accuracy
            )

            # Initialize TTS (keep existing for now)
            self.tts_manager = TTSManager(self.config.audio)

            # Initialize voice workflow manager
            self.voice_workflow = VoiceWorkflowManager(self)
            self.voice_indicator = VoiceRecordingIndicator()

            # Legacy compatibility (fallback to old system if needed)
            self.audio_recorder = None
            self.stt_manager = None

        except Exception as e:
            self.notify(f"Local audio init failed: {e!s}, using mock components", severity="warning")
            # Create mock components for testing
            self.local_audio_recorder = MockLocalAudioRecorder(
                sample_rate=self.config.audio.sample_rate
            )
            self.voice_handler = MockLocalVoiceInputHandler(self.local_audio_recorder)
            self.local_stt_engine = MockLocalSTTEngine()
            self.tts_manager = TTSManager(self.config.audio)
            self.voice_workflow = VoiceWorkflowManager(self)
            self.voice_indicator = VoiceRecordingIndicator()

            # Legacy compatibility
            self.audio_recorder = None
            self.stt_manager = None

    def _apply_theme(self) -> None:
        """Apply the current theme's CSS to the app."""
        try:
            theme_css = self.theme_manager.get_theme_css()
            self.CSS = theme_css
        except Exception as e:
            # Fallback to minimal working CSS if theme fails
            self.notify(f"Theme error: {e}, using fallback", severity="warning")
            self.CSS = """
            Screen { 
                background: $primary; 
            }
            """

    def action_toggle_voice(self) -> None:
        """Toggle voice input mode."""
        if self.mode == AppMode.VOICE_LIVE:
            self.action_switch_mode("CHAT")
        else:
            self.action_switch_mode("VOICE-LIVE")

    async def action_push_to_talk(self) -> None:
        """Handle legacy push-to-talk (space bar in voice mode)."""
        if self.mode != AppMode.VOICE_LIVE or not self.voice_handler:
            return

        if self.voice_handler.is_recording:
            # Stop recording and transcribe using new workflow
            await self.voice_workflow.stop_voice_workflow()
        else:
            # Start recording using new workflow
            await self.voice_workflow.start_voice_workflow()

    async def action_enhanced_voice_input(self) -> None:
        """Handle enhanced voice input (double-shift)."""
        if not hasattr(self, 'voice_workflow'):
            self.notify("Voice system not available", severity="warning")
            return

        if self.voice_workflow.is_recording:
            # Stop recording and show workflow panel
            await self.voice_workflow.stop_voice_workflow()
        else:
            # Start recording
            await self.voice_workflow.start_voice_workflow()

    def on_key(self, event: events.Key) -> None:
        """Handle key events for push-to-talk."""
        if event.key == "space" and self.mode == AppMode.VOICE_LIVE:
            asyncio.create_task(self.action_push_to_talk())

    async def _handle_command(self, command: str) -> None:
        """Handle slash commands."""
        parts = command.split()
        cmd = parts[0].lower()

        if cmd == "/tts":
            if len(parts) > 1:
                if parts[1].lower() == "on":
                    if self.tts_manager:
                        self.tts_manager.is_enabled = True
                    self.notify("TTS enabled")
                elif parts[1].lower() == "off":
                    if self.tts_manager:
                        self.tts_manager.is_enabled = False
                    self.notify("TTS disabled")
            else:
                # Toggle
                if self.tts_manager:
                    state = self.tts_manager.toggle()
                    self.notify(f"TTS {'enabled' if state else 'disabled'}")
                else:
                    self.notify("TTS not available", severity="warning")
        else:
            self.notify(f"Unknown command: {cmd}", severity="warning")

    def _open_settings(self) -> None:
        """Open the settings panel."""
        self.push_screen(SettingsPanel(self.config), self._on_settings_closed)

    def action_open_settings(self) -> None:
        """Action to open settings panel."""
        self.notify("Opening settings panel...")
        try:
            self._open_settings()
        except Exception as e:
            self.notify(f"Error opening settings: {e}", severity="error")

    async def _on_settings_closed(self, config: Config) -> None:
        """Handle settings panel close."""
        if config != self.config:
            # Settings changed, save and reload components
            self.config = config
            self.config.save()

            # Reinitialize components that depend on config
            self._init_llm_client()
            self._init_audio_components()

            self.notify("Settings saved", timeout=2)

    def _open_logs(self) -> None:
        """Open the log viewer."""
        self.push_screen(LogViewer(self.history_manager, self.config.active_profile))

    def action_open_logs(self) -> None:
        """Action to open log viewer."""
        self._open_logs()

    def _switch_theme(self, theme_name: str) -> None:
        """Switch to a different theme."""
        if self.theme_manager.set_theme(theme_name):
            self._apply_theme()
            self.refresh()
            self.notify(f"Switched to {theme_name} theme", timeout=2)
        else:
            self.notify(f"Failed to switch to {theme_name} theme", severity="error")


def main() -> None:
    """Entry point for the application."""
    app = VoiceAssistantApp()
    app.run()


if __name__ == "__main__":
    main()

