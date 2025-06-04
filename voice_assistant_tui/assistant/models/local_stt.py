"""Local Speech-to-Text using faster-whisper."""
import asyncio
from pathlib import Path

try:
    from faster_whisper import WhisperModel
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False


class LocalSTTEngine:
    """Local Speech-to-Text engine using faster-whisper."""

    def __init__(
        self,
        model_size: str = "small",
        device: str = "cpu",
        compute_type: str = "int8",
        download_root: Path | None = None
    ) -> None:
        if not STT_AVAILABLE:
            raise RuntimeError("faster-whisper not available")

        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type

        # Set download root to bundle models locally
        self.download_root = download_root or Path.home() / ".voice-assistant" / "models" / "whisper"
        self.download_root.mkdir(parents=True, exist_ok=True)

        self.model: WhisperModel | None = None
        self._loading = False

    async def load_model(self) -> None:
        """Load the Whisper model."""
        if self.model is not None or self._loading:
            return

        self._loading = True
        try:
            # Load model in executor to avoid blocking
            self.model = await asyncio.get_event_loop().run_in_executor(
                None,
                self._load_model_sync
            )
        finally:
            self._loading = False

    def _load_model_sync(self) -> WhisperModel:
        """Synchronously load the model."""
        return WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type,
            download_root=str(self.download_root)
        )

    async def transcribe(self, audio_path: Path) -> str:
        """Transcribe audio file to text."""
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Ensure model is loaded
        await self.load_model()

        if self.model is None:
            raise RuntimeError("Whisper model not loaded")

        # Transcribe in executor to avoid blocking
        segments, info = await asyncio.get_event_loop().run_in_executor(
            None,
            self.model.transcribe,
            str(audio_path)
        )

        # Combine all segments into text
        transcription = ""
        for segment in segments:
            transcription += segment.text

        return transcription.strip()

    async def transcribe_with_timestamps(self, audio_path: Path) -> list[dict]:
        """Transcribe with word-level timestamps."""
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        await self.load_model()

        if self.model is None:
            raise RuntimeError("Whisper model not loaded")

        segments, info = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: self.model.transcribe(str(audio_path), word_timestamps=True)
        )

        result = []
        for segment in segments:
            segment_data = {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
                "words": []
            }

            for word in segment.words:
                segment_data["words"].append({
                    "start": word.start,
                    "end": word.end,
                    "word": word.word,
                    "probability": word.probability
                })

            result.append(segment_data)

        return result

    def get_model_info(self) -> dict:
        """Get information about the loaded model."""
        return {
            "model_size": self.model_size,
            "device": self.device,
            "compute_type": self.compute_type,
            "download_root": str(self.download_root),
            "loaded": self.model is not None
        }

    def get_available_models(self) -> list[str]:
        """Get list of available model sizes."""
        return ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"]

    def get_model_sizes(self) -> dict[str, str]:
        """Get model sizes and descriptions."""
        return {
            "tiny": "39 MB - Fastest, basic accuracy",
            "base": "74 MB - Good speed/accuracy balance",
            "small": "244 MB - Better accuracy (recommended)",
            "medium": "769 MB - High accuracy",
            "large": "1550 MB - Highest accuracy",
            "large-v2": "1550 MB - Latest large model",
            "large-v3": "1550 MB - Most recent large model"
        }

    async def download_model(self, model_size: str) -> None:
        """Pre-download a model for offline use."""
        if model_size not in self.get_available_models():
            raise ValueError(f"Invalid model size: {model_size}")

        # Create temporary model instance to trigger download
        await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: WhisperModel(
                model_size,
                device=self.device,
                compute_type=self.compute_type,
                download_root=str(self.download_root)
            )
        )

    def __del__(self) -> None:
        """Cleanup resources."""
        if hasattr(self, 'model') and self.model:
            # faster-whisper handles cleanup automatically
            pass


class MockLocalSTTEngine:
    """Mock STT engine for testing."""

    def __init__(self, **kwargs) -> None:
        self.model_size = kwargs.get('model_size', 'small')
        self.device = kwargs.get('device', 'cpu')
        self.mock_responses = [
            "Hello, this is a test transcription.",
            "How are you doing today?",
            "This is working great!",
            "Voice recognition is amazing."
        ]
        self.response_index = 0

    async def load_model(self) -> None:
        """Mock load model."""
        await asyncio.sleep(0.1)  # Simulate loading time

    async def transcribe(self, audio_path: Path) -> str:
        """Mock transcribe audio."""
        # Simulate processing time
        await asyncio.sleep(0.5)

        # Return mock response
        response = self.mock_responses[self.response_index % len(self.mock_responses)]
        self.response_index += 1
        return response

    async def transcribe_with_timestamps(self, audio_path: Path) -> list[dict]:
        """Mock transcribe with timestamps."""
        await asyncio.sleep(0.5)

        text = await self.transcribe(audio_path)
        words = text.split()

        result = [{
            "start": 0.0,
            "end": len(words) * 0.5,
            "text": text,
            "words": [
                {
                    "start": i * 0.5,
                    "end": (i + 1) * 0.5,
                    "word": word,
                    "probability": 0.95
                }
                for i, word in enumerate(words)
            ]
        }]

        return result

    def get_model_info(self) -> dict:
        """Mock model info."""
        return {
            "model_size": self.model_size,
            "device": self.device,
            "compute_type": "mock",
            "download_root": "/tmp/mock",
            "loaded": True
        }

    def get_available_models(self) -> list[str]:
        """Mock available models."""
        return ["tiny", "base", "small", "medium", "large"]

    def get_model_sizes(self) -> dict[str, str]:
        """Mock model sizes."""
        return {
            "tiny": "Mock tiny model",
            "base": "Mock base model",
            "small": "Mock small model",
            "medium": "Mock medium model",
            "large": "Mock large model"
        }

    async def download_model(self, model_size: str) -> None:
        """Mock download model."""
        await asyncio.sleep(1.0)  # Simulate download time
