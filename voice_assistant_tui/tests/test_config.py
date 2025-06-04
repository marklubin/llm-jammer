import tempfile
from pathlib import Path

import pytest

from assistant.models.config import AppearanceConfig, AudioConfig, Config, LLMConfig


def test_llm_config_defaults():
    """Test LLM config default values."""
    config = LLMConfig()
    assert config.api_key == ""
    assert config.api_base == "https://api.openai.com/v1"
    assert config.model == "gpt-3.5-turbo"
    assert config.temperature == 0.7
    assert config.max_tokens == 2000
    assert config.stream is True


def test_llm_config_validation():
    """Test LLM config validation."""
    # Temperature must be between 0 and 2
    with pytest.raises(ValueError):
        LLMConfig(temperature=-0.1)

    with pytest.raises(ValueError):
        LLMConfig(temperature=2.1)

    # Max tokens must be positive
    with pytest.raises(ValueError):
        LLMConfig(max_tokens=0)


def test_audio_config_defaults():
    """Test audio config default values."""
    config = AudioConfig()
    assert config.stt_engine == "whisper"
    assert config.tts_engine == "piper"
    assert config.recording_device is None
    assert config.playback_device is None
    assert config.sample_rate == 16000


def test_appearance_config_defaults():
    """Test appearance config default values."""
    config = AppearanceConfig()
    assert config.theme == "default"
    assert config.show_timestamps is False
    assert config.compact_mode is False


def test_config_save_and_load():
    """Test saving and loading configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "test_config.json"

        # Create config with custom values
        config = Config()
        config.llm.api_key = "test-key"
        config.llm.model = "gpt-4"
        config.active_profile = "test-profile"

        # Save config
        config.save(config_path)

        # Verify file exists
        assert config_path.exists()

        # Load config
        loaded_config = Config.load(config_path)

        # Verify values
        assert loaded_config.llm.api_key == "test-key"
        assert loaded_config.llm.model == "gpt-4"
        assert loaded_config.active_profile == "test-profile"


def test_config_creates_default_if_missing():
    """Test that loading a non-existent config creates a default."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "missing_config.json"

        # Load non-existent config
        config = Config.load(config_path)

        # Should create default config
        assert config_path.exists()
        assert config.llm.model == "gpt-3.5-turbo"
        assert config.active_profile == "default"

