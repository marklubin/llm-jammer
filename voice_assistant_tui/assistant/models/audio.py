import asyncio
import wave
from datetime import datetime
from pathlib import Path

import pyaudio


class AudioRecorder:
    """Handles audio recording for voice input."""

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_size: int = 1024,
        device_index: int | None = None
    ) -> None:
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.device_index = device_index

        self.audio = pyaudio.PyAudio()
        self.stream: pyaudio.Stream | None = None
        self.frames: list[bytes] = []
        self.is_recording = False

    def start_recording(self) -> None:
        """Start recording audio."""
        if self.is_recording:
            return

        self.frames = []
        self.is_recording = True

        try:
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            self.stream.start_stream()
        except Exception as e:
            self.is_recording = False
            raise RuntimeError(f"Failed to start recording: {e}") from e

    def stop_recording(self) -> Path | None:
        """Stop recording and save to file."""
        if not self.is_recording:
            return None

        self.is_recording = False

        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None

        if not self.frames:
            return None

        # Save to temporary file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(f"/tmp/va_recording_{timestamp}.wav")

        with wave.open(str(output_path), 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(self.sample_rate)
            wf.writeframes(b''.join(self.frames))

        return output_path

    def _audio_callback(self, in_data: bytes, frame_count: int, time_info: dict, status: int) -> tuple[bytes, int]:
        """Callback for audio stream."""
        if self.is_recording:
            self.frames.append(in_data)
        return (in_data, pyaudio.paContinue)

    def list_devices(self) -> list[dict[str, any]]:
        """List available audio input devices."""
        devices = []
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxInputChannels']
                })
        return devices

    def __del__(self) -> None:
        """Cleanup audio resources."""
        if hasattr(self, 'stream') and self.stream:
            self.stream.close()
        if hasattr(self, 'audio'):
            self.audio.terminate()


class VoiceInputHandler:
    """Manages voice input state and coordination."""

    def __init__(self, recorder: AudioRecorder) -> None:
        self.recorder = recorder
        self.is_recording = False
        self.recording_task: asyncio.Task | None = None

    async def start_push_to_talk(self) -> None:
        """Start push-to-talk recording."""
        if self.is_recording:
            return

        self.is_recording = True

        try:
            await asyncio.get_event_loop().run_in_executor(
                None, self.recorder.start_recording
            )
        except Exception:
            self.is_recording = False
            raise

    async def stop_push_to_talk(self) -> Path | None:
        """Stop push-to-talk recording and return audio file path."""
        if not self.is_recording:
            return None

        self.is_recording = False

        audio_path = await asyncio.get_event_loop().run_in_executor(
            None, self.recorder.stop_recording
        )

        return audio_path

    def toggle_recording(self) -> bool:
        """Toggle recording state. Returns True if started, False if stopped."""
        if self.is_recording:
            asyncio.create_task(self.stop_push_to_talk())
            return False
        else:
            asyncio.create_task(self.start_push_to_talk())
            return True

