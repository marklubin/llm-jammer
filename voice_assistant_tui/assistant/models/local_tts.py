"""Local Text-to-Speech engine with voice configuration and cloning support."""
import asyncio
import hashlib
import json
import platform
import tempfile
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

try:
    import wave

    import numpy as np
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False


@dataclass
class VoiceProfile:
    """Voice profile configuration."""
    id: str
    name: str
    engine: str  # "pyttsx3", "edge-tts", "custom"
    engine_id: str  # Engine-specific voice ID
    rate: int = 150  # Words per minute
    pitch: float = 1.0  # Pitch modifier
    volume: float = 1.0  # Volume level
    language: str = "en-US"
    gender: str = "neutral"
    description: str = ""
    custom_model_path: Path | None = None  # For custom voice models


class TTSEngine(ABC):
    """Abstract base class for TTS engines."""

    @abstractmethod
    async def speak(self, text: str, voice_profile: VoiceProfile) -> Path:
        """Synthesize speech and return audio file path."""
        pass

    @abstractmethod
    async def speak_stream(self, text: str, voice_profile: VoiceProfile) -> AsyncIterator[bytes]:
        """Stream synthesized speech as it's generated."""
        pass

    @abstractmethod
    def get_available_voices(self) -> list[VoiceProfile]:
        """Get list of available voices for this engine."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this engine is available."""
        pass


class Pyttsx3Engine(TTSEngine):
    """Local TTS engine using pyttsx3 (offline)."""

    def __init__(self):
        self.engine = None
        if PYTTSX3_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
            except Exception:
                # Failed to initialize pyttsx3
                pass

    def is_available(self) -> bool:
        """Check if pyttsx3 is available."""
        return PYTTSX3_AVAILABLE and self.engine is not None

    def get_available_voices(self) -> list[VoiceProfile]:
        """Get available pyttsx3 voices."""
        if not self.is_available():
            return []

        voices = []
        try:
            for voice in self.engine.getProperty('voices'):
                # Parse voice info
                voice_id = voice.id
                name = voice.name or voice_id.split('.')[-1]
                lang = getattr(voice, 'languages', ['en-US'])[0] if hasattr(voice, 'languages') else 'en-US'
                gender = "female" if "female" in name.lower() else "male" if "male" in name.lower() else "neutral"

                profile = VoiceProfile(
                    id=f"pyttsx3_{voice_id}",
                    name=name,
                    engine="pyttsx3",
                    engine_id=voice_id,
                    language=lang,
                    gender=gender,
                    description=f"System voice: {name}"
                )
                voices.append(profile)
        except Exception:
            # Error getting pyttsx3 voices
            pass

        return voices

    async def speak(self, text: str, voice_profile: VoiceProfile) -> Path:
        """Synthesize speech using pyttsx3."""
        if not self.is_available():
            raise RuntimeError("pyttsx3 not available")

        # Create temporary file
        output_path = Path(tempfile.gettempdir()) / f"tts_{hashlib.md5(text.encode()).hexdigest()}.wav"

        # Run synthesis in executor
        await asyncio.get_event_loop().run_in_executor(
            None, self._synthesize_sync, text, voice_profile, output_path
        )

        return output_path

    def _synthesize_sync(self, text: str, voice_profile: VoiceProfile, output_path: Path) -> None:
        """Synchronously synthesize speech."""
        # Set voice properties
        self.engine.setProperty('voice', voice_profile.engine_id)
        self.engine.setProperty('rate', voice_profile.rate)
        self.engine.setProperty('volume', voice_profile.volume)

        # Save to file
        self.engine.save_to_file(text, str(output_path))
        self.engine.runAndWait()

    async def speak_stream(self, text: str, voice_profile: VoiceProfile) -> AsyncIterator[bytes]:
        """Stream speech (not supported by pyttsx3, returns full audio)."""
        # pyttsx3 doesn't support streaming, so generate full audio first
        audio_path = await self.speak(text, voice_profile)

        # Read and yield audio chunks
        chunk_size = 4096
        with open(audio_path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                yield chunk

        # Clean up
        audio_path.unlink(missing_ok=True)


class EdgeTTSEngine(TTSEngine):
    """TTS engine using edge-tts (requires internet)."""

    def __init__(self):
        self._voice_cache = None

    def is_available(self) -> bool:
        """Check if edge-tts is available."""
        return EDGE_TTS_AVAILABLE

    async def _get_voices(self) -> list[dict[str, Any]]:
        """Get available edge-tts voices."""
        if self._voice_cache is None:
            try:
                voices = await edge_tts.list_voices()
                self._voice_cache = voices
            except Exception:
                # Failed to get edge-tts voices
                pass
                self._voice_cache = []
        return self._voice_cache

    def get_available_voices(self) -> list[VoiceProfile]:
        """Get available edge-tts voices (sync wrapper)."""
        if not self.is_available():
            return []

        # Run async method in new event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        voices_data = loop.run_until_complete(self._get_voices())
        loop.close()

        voices = []
        for voice_data in voices_data:
            profile = VoiceProfile(
                id=f"edge_{voice_data['ShortName']}",
                name=voice_data['FriendlyName'],
                engine="edge-tts",
                engine_id=voice_data['ShortName'],
                language=voice_data['Locale'],
                gender=voice_data['Gender'].lower(),
                description=f"Edge TTS: {voice_data['FriendlyName']}"
            )
            voices.append(profile)

        return voices

    async def speak(self, text: str, voice_profile: VoiceProfile) -> Path:
        """Synthesize speech using edge-tts."""
        if not self.is_available():
            raise RuntimeError("edge-tts not available")

        # Create temporary file
        output_path = Path(tempfile.gettempdir()) / f"tts_{hashlib.md5(text.encode()).hexdigest()}.mp3"

        # Create TTS instance
        tts = edge_tts.Communicate(text, voice_profile.engine_id)

        # Save to file
        await tts.save(str(output_path))

        return output_path

    async def speak_stream(self, text: str, voice_profile: VoiceProfile) -> AsyncIterator[bytes]:
        """Stream speech as it's generated."""
        if not self.is_available():
            raise RuntimeError("edge-tts not available")

        # Create TTS instance
        tts = edge_tts.Communicate(
            text,
            voice_profile.engine_id,
            rate=f"{int((voice_profile.rate - 150) / 150 * 100):+d}%",  # Convert to percentage
            volume=f"{int((voice_profile.volume - 1.0) * 100):+d}%",
            pitch=f"{int((voice_profile.pitch - 1.0) * 50):+d}Hz"
        )

        # Stream audio data
        async for chunk in tts.stream():
            if chunk["type"] == "audio":
                yield chunk["data"]


class LocalTTSManager:
    """Manages local TTS engines and voice profiles."""

    def __init__(self, config_dir: Path | None = None):
        self.config_dir = config_dir or Path.home() / ".voice-assistant" / "tts"
        self.config_dir.mkdir(parents=True, exist_ok=True)

        self.voices_dir = self.config_dir / "voices"
        self.voices_dir.mkdir(exist_ok=True)

        self.custom_voices_dir = self.config_dir / "custom_voices"
        self.custom_voices_dir.mkdir(exist_ok=True)

        # Initialize engines
        self.engines: dict[str, TTSEngine] = {
            "pyttsx3": Pyttsx3Engine(),
            "edge-tts": EdgeTTSEngine()
        }

        # Load configuration
        self.config = self._load_config()
        self.voice_profiles = self._load_voice_profiles()
        self._discover_system_voices()

    def _load_config(self) -> dict[str, Any]:
        """Load TTS configuration."""
        config_file = self.config_dir / "config.json"
        if config_file.exists():
            with open(config_file) as f:
                return json.load(f)

        # Default config
        default_config = {
            "default_voice": "system_default",
            "auto_tts": False,
            "stream_tts": True,
            "cache_audio": True,
            "preferred_engine": "pyttsx3"  # Prefer offline engine
        }

        # Save default config
        with open(config_file, 'w') as f:
            json.dump(default_config, f, indent=2)

        return default_config

    def _save_config(self) -> None:
        """Save TTS configuration."""
        config_file = self.config_dir / "config.json"
        with open(config_file, 'w') as f:
            json.dump(self.config, f, indent=2)

    def _load_voice_profiles(self) -> dict[str, VoiceProfile]:
        """Load saved voice profiles."""
        profiles = {}

        # Add default system voice
        profiles["system_default"] = VoiceProfile(
            id="system_default",
            name="System Default",
            engine="pyttsx3",
            engine_id="",
            description="Default system voice"
        )

        # Load custom profiles
        for profile_file in self.voices_dir.glob("*.json"):
            try:
                with open(profile_file) as f:
                    data = json.load(f)
                    profile = VoiceProfile(**data)
                    profiles[profile.id] = profile
            except Exception:
                # Failed to load voice profile, skip invalid file
                pass

        return profiles

    def _discover_system_voices(self) -> None:
        """Discover and add system voices to profiles."""
        # Discover pyttsx3 voices
        if self.engines["pyttsx3"].is_available():
            for voice in self.engines["pyttsx3"].get_available_voices():
                if voice.id not in self.voice_profiles:
                    self.voice_profiles[voice.id] = voice

        # Discover edge-tts voices (popular ones)
        if self.engines["edge-tts"].is_available():
            # Add some popular edge-tts voices
            popular_voices = [
                VoiceProfile(
                    id="edge_en-US-JennyNeural",
                    name="Jenny (Neural)",
                    engine="edge-tts",
                    engine_id="en-US-JennyNeural",
                    language="en-US",
                    gender="female",
                    description="Natural female voice (US)"
                ),
                VoiceProfile(
                    id="edge_en-US-GuyNeural",
                    name="Guy (Neural)",
                    engine="edge-tts",
                    engine_id="en-US-GuyNeural",
                    language="en-US",
                    gender="male",
                    description="Natural male voice (US)"
                ),
                VoiceProfile(
                    id="edge_en-GB-SoniaNeural",
                    name="Sonia (Neural)",
                    engine="edge-tts",
                    engine_id="en-GB-SoniaNeural",
                    language="en-GB",
                    gender="female",
                    description="Natural female voice (UK)"
                )
            ]

            for voice in popular_voices:
                if voice.id not in self.voice_profiles:
                    self.voice_profiles[voice.id] = voice

    def get_available_voices(self) -> list[VoiceProfile]:
        """Get all available voice profiles."""
        return list(self.voice_profiles.values())

    def get_voice(self, voice_id: str) -> VoiceProfile | None:
        """Get a specific voice profile."""
        return self.voice_profiles.get(voice_id)

    def set_default_voice(self, voice_id: str) -> bool:
        """Set the default voice."""
        if voice_id in self.voice_profiles:
            self.config["default_voice"] = voice_id
            self._save_config()
            return True
        return False

    def get_default_voice(self) -> VoiceProfile:
        """Get the default voice profile."""
        voice_id = self.config.get("default_voice", "system_default")
        return self.voice_profiles.get(voice_id, self.voice_profiles["system_default"])

    def set_auto_tts(self, enabled: bool) -> None:
        """Enable/disable auto TTS for responses."""
        self.config["auto_tts"] = enabled
        self._save_config()

    def is_auto_tts_enabled(self) -> bool:
        """Check if auto TTS is enabled."""
        return self.config.get("auto_tts", False)

    def add_custom_voice(self, voice_file: Path, name: str, description: str = "") -> VoiceProfile:
        """Add a custom voice from a voice file."""
        # Copy voice file to custom voices directory
        voice_id = f"custom_{hashlib.md5(name.encode()).hexdigest()[:8]}"
        dest_path = self.custom_voices_dir / f"{voice_id}.wav"

        import shutil
        shutil.copy2(voice_file, dest_path)

        # Create voice profile
        profile = VoiceProfile(
            id=voice_id,
            name=name,
            engine="custom",
            engine_id=str(dest_path),
            description=description or f"Custom voice: {name}",
            custom_model_path=dest_path
        )

        # Save profile
        profile_file = self.voices_dir / f"{voice_id}.json"
        with open(profile_file, 'w') as f:
            json.dump({
                "id": profile.id,
                "name": profile.name,
                "engine": profile.engine,
                "engine_id": profile.engine_id,
                "description": profile.description,
                "custom_model_path": str(profile.custom_model_path)
            }, f, indent=2)

        # Add to profiles
        self.voice_profiles[voice_id] = profile

        return profile

    async def speak(self, text: str, voice_id: str | None = None) -> Path:
        """Synthesize speech with specified or default voice."""
        voice = self.get_voice(voice_id) if voice_id else self.get_default_voice()

        # Get appropriate engine
        engine = self.engines.get(voice.engine)
        if not engine or not engine.is_available():
            # Fallback to available engine
            for eng_name, eng in self.engines.items():
                if eng.is_available():
                    engine = eng
                    # Update voice to use this engine
                    voice = VoiceProfile(
                        id=voice.id,
                        name=voice.name,
                        engine=eng_name,
                        engine_id="",  # Use default
                        rate=voice.rate,
                        pitch=voice.pitch,
                        volume=voice.volume,
                        language=voice.language,
                        gender=voice.gender,
                        description=voice.description
                    )
                    break

        if not engine:
            raise RuntimeError("No TTS engine available")

        return await engine.speak(text, voice)

    async def speak_stream(self, text: str, voice_id: str | None = None) -> AsyncIterator[bytes]:
        """Stream synthesized speech."""
        voice = self.get_voice(voice_id) if voice_id else self.get_default_voice()

        # Get appropriate engine
        engine = self.engines.get(voice.engine)
        if not engine or not engine.is_available():
            # Fallback to available engine
            for eng_name, eng in self.engines.items():
                if eng.is_available():
                    engine = eng
                    # Update voice for this engine
                    voice.engine = eng_name
                    break

        if not engine:
            raise RuntimeError("No TTS engine available")

        async for chunk in engine.speak_stream(text, voice):
            yield chunk

    def get_platform_dependencies(self) -> dict[str, list[str]]:
        """Get platform-specific dependencies for TTS."""
        system = platform.system().lower()

        deps = {
            "darwin": [  # macOS
                "# macOS - Uses system speech synthesis",
                "# No additional dependencies required",
                "# pyttsx3 uses NSSpeechSynthesizer (built-in)",
                "# edge-tts requires internet connection"
            ],
            "linux": [  # Linux
                "# Linux - Requires speech synthesis engine",
                "sudo apt-get install espeak",  # For Ubuntu/Debian
                "# OR",
                "sudo apt-get install festival",  # Alternative
                "# OR",
                "sudo apt-get install libespeak-dev",  # For development",
                "# For better quality:",
                "sudo apt-get install speech-dispatcher",
                "# edge-tts requires internet connection"
            ],
            "windows": [  # Windows
                "# Windows - Uses SAPI5 (built-in)",
                "# No additional dependencies required",
                "# pyttsx3 uses Windows Speech API",
                "# edge-tts requires internet connection"
            ],
            "android": [  # Android (Termux)
                "# Android (Termux)",
                "pkg install espeak",
                "pkg install flite",  # Alternative lightweight TTS
                "# Note: Limited voice options on Android",
                "# edge-tts recommended for better quality"
            ],
            "ios": [  # iOS (iSH or similar)
                "# iOS - Limited TTS support",
                "# Use edge-tts with internet connection",
                "# Native TTS not accessible from terminal",
                "# Consider using shortcuts for TTS integration"
            ]
        }

        return deps.get(system, deps.get("linux"))  # Default to Linux


class MockTTSEngine(TTSEngine):
    """Mock TTS engine for testing."""

    def is_available(self) -> bool:
        """Always available for testing."""
        return True

    def get_available_voices(self) -> list[VoiceProfile]:
        """Get mock voices."""
        return [
            VoiceProfile(
                id="mock_voice_1",
                name="Mock Voice 1",
                engine="mock",
                engine_id="mock1",
                gender="female",
                description="Mock female voice"
            ),
            VoiceProfile(
                id="mock_voice_2",
                name="Mock Voice 2",
                engine="mock",
                engine_id="mock2",
                gender="male",
                description="Mock male voice"
            )
        ]

    async def speak(self, text: str, voice_profile: VoiceProfile) -> Path:
        """Create mock audio file."""
        output_path = Path(tempfile.gettempdir()) / f"mock_tts_{hashlib.md5(text.encode()).hexdigest()}.wav"

        # Create empty WAV file
        if AUDIO_AVAILABLE:
            with wave.open(str(output_path), 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(16000)
                # Write 1 second of silence
                silence = np.zeros(16000, dtype=np.int16)
                wf.writeframes(silence.tobytes())
        else:
            # Just create empty file
            output_path.touch()

        return output_path

    async def speak_stream(self, text: str, voice_profile: VoiceProfile) -> AsyncIterator[bytes]:
        """Stream mock audio."""
        # Yield some mock audio chunks
        for _ in range(10):
            yield b'\x00' * 1024  # Silent audio chunks
            await asyncio.sleep(0.1)  # Simulate streaming delay
