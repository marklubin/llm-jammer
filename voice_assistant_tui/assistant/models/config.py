import json
from pathlib import Path

from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """Configuration for LLM provider."""

    api_key: str = Field(default="", description="API key for the LLM provider")
    api_base: str = Field(default="https://api.openai.com/v1", description="Base URL for API")
    model: str = Field(default="gpt-3.5-turbo", description="Model to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2000, ge=1)
    stream: bool = Field(default=True)


class AudioConfig(BaseModel):
    """Configuration for audio settings."""

    stt_engine: str = Field(default="whisper", description="Speech-to-text engine")
    tts_engine: str = Field(default="piper", description="Text-to-speech engine")
    recording_device: str | None = None
    playback_device: str | None = None
    sample_rate: int = Field(default=16000)


class AppearanceConfig(BaseModel):
    """Configuration for UI appearance."""

    theme: str = Field(default="dark")
    show_timestamps: bool = Field(default=False)
    compact_mode: bool = Field(default=False)


class Config(BaseModel):
    """Main application configuration."""

    llm: LLMConfig = Field(default_factory=LLMConfig)
    audio: AudioConfig = Field(default_factory=AudioConfig)
    appearance: AppearanceConfig = Field(default_factory=AppearanceConfig)
    active_profile: str = Field(default="default")

    @classmethod
    def load(cls, path: Path | None = None) -> "Config":
        """Load configuration from file."""
        if path is None:
            path = Path.home() / ".voice-assistant" / "config.json"

        if not path.exists():
            # Create default config
            config = cls()
            config.save(path)
            return config

        with open(path) as f:
            data = json.load(f)

        return cls(**data)

    def save(self, path: Path | None = None) -> None:
        """Save configuration to file."""
        if path is None:
            path = Path.home() / ".voice-assistant" / "config.json"

        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            json.dump(self.model_dump(), f, indent=2)

