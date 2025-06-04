"""Integration tests for complete workflows."""
import asyncio
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from assistant.app import VoiceAssistantApp
from assistant.models.config import Config
from assistant.models.history import HistoryManager
from assistant.models.types import AppMode


@pytest.mark.asyncio
async def test_full_conversation_flow():
    """Test a complete conversation workflow."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Use temporary directory for logs
        with patch('pathlib.Path.home') as mock_home:
            mock_home.return_value = Path(tmpdir)
            
            with patch('assistant.models.llm_client.AsyncOpenAI') as mock_openai:
                # Setup mock responses
                responses = [
                    "Hello! I'm your AI assistant.",
                    "I can help you with various tasks.",
                    "Feel free to ask me anything!"
                ]
                
                response_idx = 0
                
                async def create_mock_stream(*args, **kwargs):
                    nonlocal response_idx
                    mock_stream = AsyncMock()
                    
                    async def mock_gen():
                        response = responses[response_idx % len(responses)]
                        response_idx += 1
                        
                        for char in response:
                            chunk = MagicMock()
                            chunk.choices = [MagicMock()]
                            chunk.choices[0].delta.content = char
                            yield chunk
                    
                    mock_stream.__aiter__.return_value = mock_gen()
                    return mock_stream
                
                mock_openai.return_value.chat.completions.create = create_mock_stream
                
                app = VoiceAssistantApp()
                
                async with app.run_test() as pilot:
                    # Send multiple messages
                    messages = ["Hello", "How are you?", "What can you do?"]
                    
                    for msg in messages:
                        for char in msg:
                            await pilot.press(char)
                        await pilot.press("enter")
                        await asyncio.sleep(0.5)
                    
                    # Check history was saved
                    log_dir = Path(tmpdir) / ".voice-assistant" / "logs" / "default"
                    assert log_dir.exists()
                    assert len(list(log_dir.glob("*.json"))) > 0
                    
                    # Clear chat
                    await pilot.press("ctrl+p")
                    await asyncio.sleep(0.1)
                    await pilot.press("c", "l", "e", "a", "r")
                    await asyncio.sleep(0.1)
                    await pilot.press("enter")
                    await asyncio.sleep(0.1)
                    
                    # Start new session
                    await pilot.press("ctrl+p")
                    await asyncio.sleep(0.1)
                    await pilot.press("n", "e", "w")
                    await asyncio.sleep(0.1)
                    await pilot.press("enter")
                    await asyncio.sleep(0.1)


@pytest.mark.asyncio
async def test_voice_to_chat_workflow():
    """Test voice input to chat response workflow."""
    with patch('assistant.models.audio.AudioRecorder'):
        with patch('assistant.models.stt.MockSTT.transcribe') as mock_transcribe:
            mock_transcribe.return_value = "What's the weather like?"
            
            with patch('assistant.models.llm_client.AsyncOpenAI') as mock_openai:
                # Mock weather response
                mock_stream = AsyncMock()
                
                async def mock_gen():
                    response = "The weather is sunny and 72°F."
                    for word in response.split():
                        chunk = MagicMock()
                        chunk.choices = [MagicMock()]
                        chunk.choices[0].delta.content = word + " "
                        yield chunk
                
                mock_stream.__aiter__.return_value = mock_gen()
                mock_openai.return_value.chat.completions.create.return_value = mock_stream
                
                app = VoiceAssistantApp()
                
                async with app.run_test() as pilot:
                    # Switch to voice mode
                    await pilot.press("v")
                    assert app.mode == AppMode.VOICE_LIVE
                    
                    # Simulate push-to-talk
                    await pilot.press("space")  # Start
                    await asyncio.sleep(0.1)
                    await pilot.press("space")  # Stop
                    await asyncio.sleep(0.3)
                    
                    # Should be back in chat mode with transcription
                    assert app.mode == AppMode.CHAT
                    
                    # Send the transcribed message
                    await pilot.press("enter")
                    await asyncio.sleep(0.5)
                    
                    # Check response was added
                    messages = list(app.chat_view.query(".message").results())
                    assert len(messages) >= 2


@pytest.mark.asyncio
async def test_error_recovery():
    """Test recovery from various errors."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Test invalid command
        await pilot.press("/", "i", "n", "v", "a", "l", "i", "d")
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        # Should show error notification
        # App should still be functional
        
        # Test mode switching still works
        await pilot.press("escape")
        assert app.mode == AppMode.COMMAND
        
        # Test chat still works
        await pilot.press("i")
        assert app.mode == AppMode.CHAT
        
        await pilot.press("t", "e", "s", "t")
        await pilot.press("enter")
        await asyncio.sleep(0.1)


@pytest.mark.asyncio
async def test_concurrent_operations():
    """Test handling concurrent operations."""
    with patch('assistant.models.tts.MockTTS.speak') as mock_speak:
        # Make TTS slow
        async def slow_speak(text):
            await asyncio.sleep(1)
        mock_speak.side_effect = slow_speak
        
        app = VoiceAssistantApp()
        
        async with app.run_test() as pilot:
            # Enable TTS
            await pilot.press("/", "t", "t", "s", " ", "o", "n")
            await pilot.press("enter")
            
            # Send multiple messages quickly
            for i in range(3):
                await pilot.press(str(i))
                await pilot.press("enter")
                await asyncio.sleep(0.1)
            
            # App should handle overlapping TTS gracefully
            # Should not crash or hang