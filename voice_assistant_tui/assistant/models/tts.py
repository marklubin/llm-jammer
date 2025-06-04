"""Text-to-Speech manager with streaming support for LLM responses."""
import asyncio
import queue
import threading
from pathlib import Path

from .config import AudioConfig
from .local_tts import LocalTTSManager, VoiceProfile

try:
    import simpleaudio
    SIMPLEAUDIO_AVAILABLE = True
except ImportError:
    SIMPLEAUDIO_AVAILABLE = False


class TTSManager:
    """Manages text-to-speech with auto-TTS for streaming responses."""

    def __init__(self, config: AudioConfig) -> None:
        self.config = config
        self.local_tts = LocalTTSManager()

        # State management
        self.is_enabled = False
        self.is_speaking = False
        self._current_task: asyncio.Task | None = None

        # Streaming TTS queue
        self._text_queue: queue.Queue[str | None] = queue.Queue()
        self._stop_event = threading.Event()
        self._tts_thread: threading.Thread | None = None

        # Auto-TTS settings
        self.auto_tts_enabled = self.local_tts.is_auto_tts_enabled()
        self.stream_chunk_size = 50  # Characters to accumulate before speaking
        self._pending_text = ""

        # Start TTS thread if auto-TTS is enabled
        if self.auto_tts_enabled:
            self._start_tts_thread()

    def _start_tts_thread(self) -> None:
        """Start the background TTS processing thread."""
        if self._tts_thread and self._tts_thread.is_alive():
            return

        self._stop_event.clear()
        self._tts_thread = threading.Thread(target=self._tts_worker, daemon=True)
        self._tts_thread.start()

    def _stop_tts_thread(self) -> None:
        """Stop the background TTS processing thread."""
        if self._tts_thread:
            self._stop_event.set()
            self._text_queue.put(None)  # Sentinel to wake up thread
            self._tts_thread.join(timeout=1.0)

    def _tts_worker(self) -> None:
        """Background worker for processing TTS queue."""
        while not self._stop_event.is_set():
            try:
                text = self._text_queue.get(timeout=0.1)
                if text is None:  # Sentinel value
                    continue

                if text and self.is_enabled:
                    # Run async speak in a new event loop
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        loop.run_until_complete(self._speak_text(text))
                    finally:
                        loop.close()

            except queue.Empty:
                continue
            except Exception:
                # Ignore TTS worker errors
                pass

    async def _speak_text(self, text: str) -> None:
        """Speak text using the local TTS engine."""
        try:
            self.is_speaking = True

            # Use streaming if available and text is long enough
            if len(text) > 100 and hasattr(self.local_tts, 'speak_stream'):
                # Stream the audio
                audio_chunks = []
                async for chunk in self.local_tts.speak_stream(text):
                    audio_chunks.append(chunk)

                # Play audio chunks
                if SIMPLEAUDIO_AVAILABLE and audio_chunks:
                    audio_data = b''.join(audio_chunks)
                    # Note: This is simplified - real implementation would need proper audio format handling
                    wave_obj = simpleaudio.WaveObject(audio_data, 1, 2, 16000)
                    play_obj = wave_obj.play()
                    play_obj.wait_done()
            else:
                # Generate complete audio file
                audio_path = await self.local_tts.speak(text)

                # Play the audio file
                if SIMPLEAUDIO_AVAILABLE and audio_path.exists():
                    wave_obj = simpleaudio.WaveObject.from_wave_file(str(audio_path))
                    play_obj = wave_obj.play()
                    play_obj.wait_done()

                # Clean up
                audio_path.unlink(missing_ok=True)

        except Exception:
            # Ignore TTS errors
            pass
        finally:
            self.is_speaking = False

    async def speak(self, text: str) -> None:
        """Speak the given text (non-streaming)."""
        if not self.is_enabled:
            return

        # Cancel any current speech
        if self._current_task and not self._current_task.done():
            self._current_task.cancel()
            try:
                await self._current_task
            except asyncio.CancelledError:
                pass

        # Create new speech task
        self._current_task = asyncio.create_task(self._speak_text(text))
        await self._current_task

    def queue_text(self, text: str) -> None:
        """Queue text for TTS processing (used for auto-TTS)."""
        if self.is_enabled and self.auto_tts_enabled:
            self._text_queue.put(text)

    def process_streaming_text(self, text_chunk: str, is_final: bool = False) -> None:
        """Process streaming text for auto-TTS."""
        if not self.is_enabled or not self.auto_tts_enabled:
            return

        # Accumulate text
        self._pending_text += text_chunk

        # Check if we should speak
        should_speak = False
        speak_text = ""

        if is_final:
            # Speak all remaining text
            speak_text = self._pending_text
            self._pending_text = ""
            should_speak = True
        else:
            # Look for sentence boundaries
            sentence_enders = ['. ', '! ', '? ', '\n']
            for ender in sentence_enders:
                if ender in self._pending_text:
                    parts = self._pending_text.split(ender, 1)
                    speak_text = parts[0] + ender.strip()
                    self._pending_text = parts[1] if len(parts) > 1 else ""
                    should_speak = True
                    break

            # If no sentence boundary but enough text accumulated
            if not should_speak and len(self._pending_text) > self.stream_chunk_size:
                # Find a good break point (word boundary)
                last_space = self._pending_text.rfind(' ', 0, self.stream_chunk_size)
                if last_space > 0:
                    speak_text = self._pending_text[:last_space]
                    self._pending_text = self._pending_text[last_space + 1:]
                    should_speak = True

        # Queue text for speaking
        if should_speak and speak_text.strip():
            self.queue_text(speak_text.strip())

    def set_voice(self, voice_id: str) -> bool:
        """Set the active voice."""
        return self.local_tts.set_default_voice(voice_id)

    def get_available_voices(self) -> list[VoiceProfile]:
        """Get list of available voices."""
        return self.local_tts.get_available_voices()

    def get_current_voice(self) -> VoiceProfile:
        """Get the current voice profile."""
        return self.local_tts.get_default_voice()

    def add_custom_voice(self, voice_file: Path, name: str, description: str = "") -> VoiceProfile:
        """Add a custom voice from a file."""
        return self.local_tts.add_custom_voice(voice_file, name, description)

    def enable_auto_tts(self, enabled: bool) -> None:
        """Enable/disable auto-TTS for streaming responses."""
        self.auto_tts_enabled = enabled
        self.local_tts.set_auto_tts(enabled)

        if enabled:
            self._start_tts_thread()
        else:
            self._stop_tts_thread()

    def is_auto_tts_enabled(self) -> bool:
        """Check if auto-TTS is enabled."""
        return self.auto_tts_enabled

    def stop(self) -> None:
        """Stop all TTS operations."""
        self.is_enabled = False
        self._stop_tts_thread()

        # Cancel current task
        if self._current_task and not self._current_task.done():
            self._current_task.cancel()

    def __del__(self) -> None:
        """Cleanup on deletion."""
        self.stop()


# Mock implementation for testing
class MockTTSManager:
    """Mock TTS manager for testing."""

    def __init__(self, config: AudioConfig) -> None:
        self.config = config
        self.is_enabled = False
        self.is_speaking = False
        self.auto_tts_enabled = False
        self._spoken_texts = []

    async def speak(self, text: str) -> None:
        """Mock speak - just record the text."""
        if self.is_enabled:
            self.is_speaking = True
            self._spoken_texts.append(text)
            await asyncio.sleep(0.1)  # Simulate speaking time
            self.is_speaking = False

    def queue_text(self, text: str) -> None:
        """Mock queue text."""
        if self.is_enabled and self.auto_tts_enabled:
            self._spoken_texts.append(f"[QUEUED] {text}")

    def process_streaming_text(self, text_chunk: str, is_final: bool = False) -> None:
        """Mock process streaming text."""
        if self.is_enabled and self.auto_tts_enabled:
            if is_final:
                self._spoken_texts.append(f"[STREAM-FINAL] {text_chunk}")
            else:
                self._spoken_texts.append(f"[STREAM] {text_chunk}")

    def set_voice(self, voice_id: str) -> bool:
        """Mock set voice."""
        return True

    def get_available_voices(self) -> list:
        """Mock get voices."""
        return []

    def get_current_voice(self) -> dict:
        """Mock get current voice."""
        return {"id": "mock", "name": "Mock Voice"}

    def enable_auto_tts(self, enabled: bool) -> None:
        """Mock enable auto-TTS."""
        self.auto_tts_enabled = enabled

    def is_auto_tts_enabled(self) -> bool:
        """Mock check auto-TTS."""
        return self.auto_tts_enabled

    def stop(self) -> None:
        """Mock stop."""
        self.is_enabled = False
        self.is_speaking = False

    def get_spoken_texts(self) -> list[str]:
        """Get list of spoken texts for testing."""
        return self._spoken_texts
