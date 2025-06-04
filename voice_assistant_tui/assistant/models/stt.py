import asyncio
import json
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

from .config import AudioConfig


class STTEngine(ABC):
    """Abstract base class for speech-to-text engines."""

    @abstractmethod
    async def transcribe(self, audio_path: Path) -> str:
        """Transcribe audio file to text."""
        pass


class WhisperSTT(STTEngine):
    """Whisper.cpp based STT engine."""

    def __init__(self, model_path: Path | None = None) -> None:
        self.model_path = model_path or Path.home() / ".voice-assistant" / "models" / "whisper"
        self.whisper_bin = self._find_whisper_binary()

    def _find_whisper_binary(self) -> Path | None:
        """Find whisper.cpp binary."""
        # Check common locations
        locations = [
            Path("/usr/local/bin/whisper"),
            Path.home() / ".local/bin/whisper",
            Path("./whisper"),  # Local directory
        ]

        for location in locations:
            if location.exists() and location.is_file():
                return location

        # Try to find via which
        try:
            result = subprocess.run(["which", "whisper"], capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return Path(result.stdout.strip())
        except Exception:
            pass

        return None

    async def transcribe(self, audio_path: Path) -> str:
        """Transcribe audio using whisper.cpp."""
        if not self.whisper_bin:
            # Fallback to mock transcription for development
            return "[whisper.cpp not found - mock transcription]"

        try:
            # Run whisper.cpp
            cmd = [
                str(self.whisper_bin),
                "-m", str(self.model_path / "ggml-base.bin"),
                "-f", str(audio_path),
                "--no-timestamps",
                "--output-json"
            ]

            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                raise RuntimeError(f"Whisper failed: {stderr.decode()}")

            # Parse JSON output
            result = json.loads(stdout.decode())
            return result.get("text", "").strip()

        except Exception as e:
            # Fallback for development
            return f"[transcription error: {e!s}]"


class VoskSTT(STTEngine):
    """Vosk based STT engine."""

    def __init__(self, model_path: Path | None = None) -> None:
        self.model_path = model_path or Path.home() / ".voice-assistant" / "models" / "vosk"
        self._model = None
        self._recognizer = None

    def _init_vosk(self) -> None:
        """Initialize Vosk model (lazy loading)."""
        try:
            import vosk

            if not self.model_path.exists():
                raise RuntimeError(f"Vosk model not found at {self.model_path}")

            self._model = vosk.Model(str(self.model_path))
            self._recognizer = vosk.KaldiRecognizer(self._model, 16000)
        except ImportError:
            pass  # Vosk not installed

    async def transcribe(self, audio_path: Path) -> str:
        """Transcribe audio using Vosk."""
        if self._model is None:
            self._init_vosk()

        if self._recognizer is None:
            # Fallback to mock transcription
            return "[vosk not available - mock transcription]"

        try:
            import wave

            # Read audio file
            wf = wave.open(str(audio_path), 'rb')

            results = []
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                if self._recognizer.AcceptWaveform(data):
                    result = json.loads(self._recognizer.Result())
                    results.append(result.get('text', ''))

            # Get final result
            result = json.loads(self._recognizer.FinalResult())
            results.append(result.get('text', ''))

            wf.close()

            return ' '.join(results).strip()

        except Exception as e:
            return f"[vosk error: {e!s}]"


class MockSTT(STTEngine):
    """Mock STT engine for testing."""

    async def transcribe(self, audio_path: Path) -> str:
        """Return mock transcription."""
        return "This is a mock transcription for testing purposes."


class STTManager:
    """Manages STT engine selection and transcription."""

    def __init__(self, config: AudioConfig) -> None:
        self.config = config
        self.engine = self._create_engine()

    def _create_engine(self) -> STTEngine:
        """Create appropriate STT engine based on config."""
        if self.config.stt_engine == "whisper":
            return WhisperSTT()
        elif self.config.stt_engine == "vosk":
            return VoskSTT()
        else:
            # Default to mock for development
            return MockSTT()

    async def transcribe(self, audio_path: Path) -> str:
        """Transcribe audio file to text."""
        return await self.engine.transcribe(audio_path)

