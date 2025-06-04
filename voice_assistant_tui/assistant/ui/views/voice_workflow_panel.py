"""Voice workflow panel for enhanced voice input control."""
import asyncio
from collections.abc import Callable
from pathlib import Path

from textual import events
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.reactive import reactive
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Static


class VoiceWorkflowPanel(ModalScreen):
    """Modal panel for voice workflow control after transcription."""

    DEFAULT_CSS = """
    VoiceWorkflowPanel {
        align: center middle;
    }
    
    .voice-workflow-container {
        width: 80;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 2;
    }
    
    .transcription-preview {
        height: 6;
        border: solid $surface;
        padding: 1;
        margin: 1 0;
        background: $surface;
        color: $text;
    }
    
    .action-buttons {
        height: 3;
        margin: 1 0;
    }
    
    .edit-input {
        margin: 1 0;
    }
    
    .status-line {
        text-align: center;
        color: $text-muted;
        margin: 1 0;
    }
    
    Button {
        margin: 0 1;
    }
    
    Button.primary {
        background: $primary;
        color: $background;
    }
    
    Button.secondary {
        background: $surface;
        color: $text;
    }
    
    Button.danger {
        background: $error;
        color: $background;
    }
    """

    transcription = reactive("")
    audio_path = reactive(None)
    is_editing = reactive(False)

    def __init__(
        self,
        transcription: str,
        audio_path: Path | None = None,
        on_send: Callable[[str], None] | None = None,
        on_re_record: Callable[[], None] | None = None,
        on_append: Callable[[str], None] | None = None,
        on_cancel: Callable[[], None] | None = None
    ) -> None:
        super().__init__()
        self.transcription = transcription
        self.audio_path = audio_path
        self.on_send = on_send
        self.on_re_record = on_re_record
        self.on_append = on_append
        self.on_cancel = on_cancel

    def compose(self) -> ComposeResult:
        with Vertical(classes="voice-workflow-container"):
            yield Label("🎙️ Voice Input Transcribed", id="title")
            yield Static(
                self.transcription,
                classes="transcription-preview",
                id="transcription-display"
            )

            # Edit input (initially hidden)
            yield Input(
                value=self.transcription,
                placeholder="Edit your message...",
                classes="edit-input",
                id="edit-input"
            )

            # Action buttons
            with Horizontal(classes="action-buttons"):
                yield Button("📤 Send", variant="primary", id="send-btn")
                yield Button("🎙️ Re-record", variant="secondary", id="rerecord-btn")
                yield Button("➕ Append", variant="secondary", id="append-btn")
                yield Button("✏️ Edit", variant="secondary", id="edit-btn")

            # Secondary buttons
            with Horizontal(classes="action-buttons"):
                yield Button("❌ Cancel", variant="default", id="cancel-btn")
                if self.audio_path:
                    yield Button("🔊 Play", variant="secondary", id="play-btn")

            yield Label("", classes="status-line", id="status")

    def on_mount(self) -> None:
        """Setup initial state when mounted."""
        # Hide edit input initially
        edit_input = self.query_one("#edit-input", Input)
        edit_input.display = False

        # Focus send button by default
        self.query_one("#send-btn", Button).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        button_id = event.button.id

        if button_id == "send-btn":
            self._handle_send()
        elif button_id == "rerecord-btn":
            self._handle_re_record()
        elif button_id == "append-btn":
            self._handle_append()
        elif button_id == "edit-btn":
            self._handle_edit()
        elif button_id == "cancel-btn":
            self._handle_cancel()
        elif button_id == "play-btn":
            self._handle_play()

    def _handle_send(self) -> None:
        """Handle send action."""
        text_to_send = self.transcription

        if self.is_editing:
            edit_input = self.query_one("#edit-input", Input)
            text_to_send = edit_input.value.strip()

        if text_to_send and self.on_send:
            self.on_send(text_to_send)

        self.dismiss()

    def _handle_re_record(self) -> None:
        """Handle re-record action."""
        if self.on_re_record:
            self.on_re_record()
        self.dismiss()

    def _handle_append(self) -> None:
        """Handle append action."""
        text_to_append = self.transcription

        if self.is_editing:
            edit_input = self.query_one("#edit-input", Input)
            text_to_append = edit_input.value.strip()

        if text_to_append and self.on_append:
            self.on_append(text_to_append)

        self.dismiss()

    def _handle_edit(self) -> None:
        """Handle edit action."""
        self.is_editing = not self.is_editing

        edit_input = self.query_one("#edit-input", Input)
        transcription_display = self.query_one("#transcription-display", Static)
        edit_btn = self.query_one("#edit-btn", Button)

        if self.is_editing:
            # Show edit input, hide display
            edit_input.display = True
            transcription_display.display = False
            edit_btn.label = "👁️ Preview"
            edit_input.focus()
        else:
            # Show display, hide edit input
            edit_input.display = False
            transcription_display.display = True
            edit_btn.label = "✏️ Edit"

            # Update transcription from edit input
            self.transcription = edit_input.value
            transcription_display.update(self.transcription)

    def _handle_cancel(self) -> None:
        """Handle cancel action."""
        if self.on_cancel:
            self.on_cancel()
        self.dismiss()

    def _handle_play(self) -> None:
        """Handle play audio action."""
        if self.audio_path and self.audio_path.exists():
            # Update status
            status = self.query_one("#status", Label)
            status.update("🔊 Playing audio...")

            # In a real implementation, you would play the audio file
            # For now, just show a message
            asyncio.create_task(self._play_audio_feedback())

    async def _play_audio_feedback(self) -> None:
        """Provide feedback for audio playback."""
        await asyncio.sleep(2)  # Simulate playback time
        try:
            status = self.query_one("#status", Label)
            status.update("Playback finished")
            await asyncio.sleep(1)
            status.update("")
        except:
            pass  # Panel might be closed

    def on_key(self, event: events.Key) -> None:
        """Handle keyboard shortcuts."""
        if event.key == "escape":
            self._handle_cancel()
        elif event.key == "enter" and not self.is_editing:
            self._handle_send()
        elif event.key == "ctrl+e":
            self._handle_edit()
        elif event.key == "ctrl+r":
            self._handle_re_record()
        elif event.key == "ctrl+a" and not self.is_editing:
            self._handle_append()

    def update_transcription(self, new_transcription: str) -> None:
        """Update the transcription text."""
        self.transcription = new_transcription
        transcription_display = self.query_one("#transcription-display", Static)
        transcription_display.update(new_transcription)

        edit_input = self.query_one("#edit-input", Input)
        edit_input.value = new_transcription


class VoiceRecordingIndicator(Static):
    """Visual indicator for voice recording state."""

    DEFAULT_CSS = """
    VoiceRecordingIndicator {
        height: 3;
        background: $panel;
        border: solid $surface;
        padding: 1;
        text-align: center;
    }
    
    VoiceRecordingIndicator.recording {
        background: $error;
        color: $background;
        text-style: bold;
    }
    
    VoiceRecordingIndicator.transcribing {
        background: $warning;
        color: $background;
        text-style: bold;
    }
    
    VoiceRecordingIndicator.ready {
        background: $success;
        color: $background;
        text-style: bold;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self.update_status("idle")

    def update_status(self, status: str, message: str = "") -> None:
        """Update the recording status."""
        self.remove_class("recording", "transcribing", "ready")

        if status == "recording":
            self.add_class("recording")
            self.update("🔴 RECORDING - Hold Shift+Shift to stop")
        elif status == "transcribing":
            self.add_class("transcribing")
            self.update("✍️ TRANSCRIBING...")
        elif status == "ready":
            self.add_class("ready")
            self.update(f"✅ READY - {message}")
        elif status == "error":
            self.update(f"❌ ERROR - {message}")
        else:  # idle
            self.update("🎙️ Press Shift+Shift to start voice input")


# Enhanced voice workflow manager
class VoiceWorkflowManager:
    """Manages the enhanced voice workflow."""

    def __init__(self, app) -> None:
        self.app = app
        self.current_transcription = ""
        self.current_audio_path: Path | None = None
        self.is_recording = False

    async def start_voice_workflow(self) -> None:
        """Start the voice input workflow."""
        if self.is_recording:
            return

        try:
            # Start recording
            self.is_recording = True
            await self._update_status("recording")

            # Get audio recorder from app
            if hasattr(self.app, 'voice_handler') and self.app.voice_handler:
                await self.app.voice_handler.start_push_to_talk()

        except Exception as e:
            await self._update_status("error", str(e))
            self.is_recording = False

    async def stop_voice_workflow(self) -> None:
        """Stop recording and start transcription."""
        if not self.is_recording:
            return

        try:
            self.is_recording = False
            await self._update_status("transcribing")

            # Stop recording and get audio file
            if hasattr(self.app, 'voice_handler') and self.app.voice_handler:
                self.current_audio_path = await self.app.voice_handler.stop_push_to_talk()

            # Transcribe audio using local STT engine
            if self.current_audio_path and hasattr(self.app, 'local_stt_engine'):
                self.current_transcription = await self.app.local_stt_engine.transcribe(
                    self.current_audio_path
                )

                # Show workflow panel
                await self._show_workflow_panel()
            else:
                await self._update_status("error", "No audio recorded")

        except Exception as e:
            await self._update_status("error", str(e))

    async def _show_workflow_panel(self) -> None:
        """Show the voice workflow panel."""
        panel = VoiceWorkflowPanel(
            transcription=self.current_transcription,
            audio_path=self.current_audio_path,
            on_send=self._handle_send,
            on_re_record=self._handle_re_record,
            on_append=self._handle_append,
            on_cancel=self._handle_cancel
        )

        await self.app.push_screen(panel)

    def _handle_send(self, text: str) -> None:
        """Handle send transcription."""
        if hasattr(self.app, 'send_message'):
            asyncio.create_task(self.app.send_message(text))

    def _handle_re_record(self) -> None:
        """Handle re-record request."""
        asyncio.create_task(self.start_voice_workflow())

    def _handle_append(self, text: str) -> None:
        """Handle append to current input."""
        if hasattr(self.app, 'chat_view') and hasattr(self.app.chat_view, 'input_field'):
            current_text = self.app.chat_view.input_field.value
            new_text = f"{current_text} {text}".strip()
            self.app.chat_view.input_field.value = new_text

    def _handle_cancel(self) -> None:
        """Handle cancel workflow."""
        # Clean up audio file if needed
        if self.current_audio_path and self.current_audio_path.exists():
            try:
                self.current_audio_path.unlink()
            except Exception:
                pass

        self.current_transcription = ""
        self.current_audio_path = None

    async def _update_status(self, status: str, message: str = "") -> None:
        """Update status indicator."""
        if hasattr(self.app, 'voice_indicator'):
            self.app.voice_indicator.update_status(status, message)
