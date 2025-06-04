"""Self-contained local audio recording using miniaudio."""
import asyncio
import struct
import tempfile
from datetime import datetime
from pathlib import Path

import numpy as np

try:
    import miniaudio
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False


class LocalAudioRecorder:
    """Self-contained audio recorder using miniaudio (no system dependencies)."""

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        device_id: str | None = None
    ) -> None:
        if not AUDIO_AVAILABLE:
            raise RuntimeError("miniaudio not available")

        self.sample_rate = sample_rate
        self.channels = channels
        self.device_id = device_id

        self.capture_device: miniaudio.CaptureDevice | None = None
        self.frames: list[bytes] = []
        self.is_recording = False
        self._recording_future: asyncio.Future | None = None

    def list_devices(self) -> list[dict[str, any]]:
        """List available audio input devices."""
        try:
            # For now, return a default device
            # miniaudio device enumeration varies by version
            return [{
                'index': 0,
                'id': 'default',
                'name': 'Default Audio Device',
                'is_default': True
            }]
        except Exception:
            # Failed to list devices
            return []

    async def start_recording(self) -> None:
        """Start recording audio."""
        if self.is_recording:
            return

        self.frames = []
        self.is_recording = True
        self._recording_future = asyncio.get_event_loop().create_future()

        try:
            # Configure capture device
            device_config = miniaudio.CaptureDeviceConfig(
                format=miniaudio.SampleFormat.SIGNED16,
                channels=self.channels,
                sample_rate=self.sample_rate,
                device_id=self.device_id
            )

            # Create and start capture device
            self.capture_device = miniaudio.CaptureDevice(
                device_config=device_config,
                callback=self._audio_callback
            )

            await asyncio.get_event_loop().run_in_executor(
                None, self.capture_device.start
            )

        except Exception as e:
            self.is_recording = False
            raise RuntimeError(f"Failed to start recording: {e}") from e

    async def stop_recording(self) -> Path | None:
        """Stop recording and save to file."""
        if not self.is_recording:
            return None

        self.is_recording = False

        try:
            if self.capture_device:
                await asyncio.get_event_loop().run_in_executor(
                    None, self.capture_device.stop
                )
                self.capture_device.close()
                self.capture_device = None

            if not self.frames:
                return None

            # Save to temporary file
            return await self._save_recording()

        except Exception:
            # Error stopping recording
            return None

    def _audio_callback(self, capture_device, audio_data):
        """Callback for audio capture."""
        if self.is_recording and audio_data:
            # Convert audio data to bytes
            if isinstance(audio_data, np.ndarray):
                audio_bytes = audio_data.tobytes()
            else:
                audio_bytes = bytes(audio_data)
            self.frames.append(audio_bytes)

    async def _save_recording(self) -> Path:
        """Save recorded audio to WAV file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(tempfile.gettempdir()) / f"va_recording_{timestamp}.wav"

        # Combine all frames
        audio_data = b''.join(self.frames)

        # Convert to numpy array for processing
        audio_array = np.frombuffer(audio_data, dtype=np.int16)

        # Write WAV file manually (simple implementation)
        await asyncio.get_event_loop().run_in_executor(
            None, self._write_wav_file, output_path, audio_array
        )

        return output_path

    def _write_wav_file(self, path: Path, audio_data: np.ndarray) -> None:
        """Write audio data to WAV file."""
        with open(path, 'wb') as f:
            # WAV header
            f.write(b'RIFF')
            f.write(struct.pack('<I', 36 + len(audio_data) * 2))  # File size
            f.write(b'WAVE')

            # Format chunk
            f.write(b'fmt ')
            f.write(struct.pack('<I', 16))  # Chunk size
            f.write(struct.pack('<H', 1))   # Audio format (PCM)
            f.write(struct.pack('<H', self.channels))  # Channels
            f.write(struct.pack('<I', self.sample_rate))  # Sample rate
            f.write(struct.pack('<I', self.sample_rate * self.channels * 2))  # Byte rate
            f.write(struct.pack('<H', self.channels * 2))  # Block align
            f.write(struct.pack('<H', 16))  # Bits per sample

            # Data chunk
            f.write(b'data')
            f.write(struct.pack('<I', len(audio_data) * 2))  # Data size
            f.write(audio_data.astype(np.int16).tobytes())

    def __del__(self) -> None:
        """Cleanup resources."""
        if hasattr(self, 'capture_device') and self.capture_device:
            try:
                self.capture_device.close()
            except Exception:
                pass


class LocalVoiceInputHandler:
    """Enhanced voice input handler for local audio processing."""

    def __init__(self, recorder: LocalAudioRecorder) -> None:
        self.recorder = recorder
        self.is_recording = False
        self.current_audio_path: Path | None = None

    async def start_push_to_talk(self) -> None:
        """Start push-to-talk recording."""
        if self.is_recording:
            return

        self.is_recording = True
        await self.recorder.start_recording()

    async def stop_push_to_talk(self) -> Path | None:
        """Stop push-to-talk recording and return audio file path."""
        if not self.is_recording:
            return None

        self.is_recording = False
        self.current_audio_path = await self.recorder.stop_recording()
        return self.current_audio_path

    async def get_last_recording(self) -> Path | None:
        """Get the path to the last recording."""
        return self.current_audio_path

    async def delete_last_recording(self) -> None:
        """Delete the last recording file."""
        if self.current_audio_path and self.current_audio_path.exists():
            try:
                self.current_audio_path.unlink()
                self.current_audio_path = None
            except Exception:
                # Failed to delete recording
                pass

    def list_input_devices(self) -> list[dict[str, any]]:
        """List available input devices."""
        return self.recorder.list_devices()


# Mock implementation for testing
class MockLocalAudioRecorder:
    """Mock local audio recorder for testing."""

    def __init__(self, **kwargs) -> None:
        self.is_recording = False
        self.sample_rate = kwargs.get('sample_rate', 16000)
        self.channels = kwargs.get('channels', 1)

    async def start_recording(self) -> None:
        """Mock start recording."""
        self.is_recording = True

    async def stop_recording(self) -> Path | None:
        """Mock stop recording."""
        if not self.is_recording:
            return None

        self.is_recording = False

        # Create mock audio file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        mock_path = Path(tempfile.gettempdir()) / f"mock_recording_{timestamp}.wav"

        # Create empty file for testing
        mock_path.touch()
        return mock_path

    def list_devices(self) -> list[dict[str, any]]:
        """Mock device list."""
        return [
            {'index': 0, 'id': 'mock-mic', 'name': 'Mock Microphone', 'is_default': True}
        ]


class MockLocalVoiceInputHandler:
    """Mock voice input handler for testing."""

    def __init__(self, recorder: MockLocalAudioRecorder) -> None:
        self.recorder = recorder
        self.is_recording = False
        self.current_audio_path: Path | None = None

    async def start_push_to_talk(self) -> None:
        """Mock start push-to-talk."""
        self.is_recording = True
        await self.recorder.start_recording()

    async def stop_push_to_talk(self) -> Path | None:
        """Mock stop push-to-talk."""
        if not self.is_recording:
            return None

        self.is_recording = False
        self.current_audio_path = await self.recorder.stop_recording()
        return self.current_audio_path

    async def get_last_recording(self) -> Path | None:
        """Mock get last recording."""
        return self.current_audio_path

    async def delete_last_recording(self) -> None:
        """Mock delete last recording."""
        self.current_audio_path = None

    def list_input_devices(self) -> list[dict[str, any]]:
        """Mock list devices."""
        return self.recorder.list_devices()
