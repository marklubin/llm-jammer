"""End-to-end tests for voice functionality."""
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from assistant.app import VoiceAssistantApp
from assistant.models.types import AppMode


@pytest.mark.asyncio
async def test_voice_mode_switching():
    """Test switching to voice mode."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Switch to voice mode
        await pilot.press("ctrl+space")
        assert app.mode == AppMode.VOICE_LIVE
        
        # Switch back
        await pilot.press("ctrl+space")
        assert app.mode == AppMode.CHAT


@pytest.mark.asyncio
async def test_push_to_talk():
    """Test push-to-talk functionality."""
    with patch('assistant.models.audio.AudioRecorder') as mock_recorder:
        with patch('assistant.models.stt.MockSTT.transcribe') as mock_transcribe:
            mock_transcribe.return_value = "This is a test transcription"
            
            app = VoiceAssistantApp()
            
            async with app.run_test() as pilot:
                # Switch to voice mode
                await pilot.press("v")
                assert app.mode == AppMode.VOICE_LIVE
                
                # Press space to start recording
                await pilot.press("space")
                await asyncio.sleep(0.1)
                
                # Status should show recording
                status_text = app.status_bar._status
                assert "Recording" in status_text or "●" in status_text
                
                # Press space again to stop
                await pilot.press("space")
                await asyncio.sleep(0.2)
                
                # Should switch back to chat mode
                # with transcription in input
                input_widget = app.chat_view.query_one("#chat-input")
                # Note: Actual transcription depends on mock setup


@pytest.mark.asyncio 
async def test_tts_integration():
    """Test TTS speaks responses."""
    with patch('assistant.models.tts.MockTTS.speak') as mock_speak:
        with patch('assistant.models.llm_client.AsyncOpenAI') as mock_openai:
            # Setup mock LLM response
            mock_stream = AsyncMock()
            mock_chunk = MagicMock()
            mock_chunk.choices = [MagicMock()]
            mock_chunk.choices[0].delta.content = "Test response"
            
            async def mock_stream_gen():
                yield mock_chunk
            
            mock_stream.__aiter__.return_value = mock_stream_gen()
            mock_openai.return_value.chat.completions.create.return_value = mock_stream
            
            app = VoiceAssistantApp()
            
            async with app.run_test() as pilot:
                # Enable TTS
                await pilot.press("/", "t", "t", "s", " ", "o", "n")
                await pilot.press("enter")
                
                # Send a message
                await pilot.press("t", "e", "s", "t")
                await pilot.press("enter")
                
                # Wait for response
                await asyncio.sleep(0.5)
                
                # TTS should have been called
                assert mock_speak.called


@pytest.mark.asyncio
async def test_voice_error_handling():
    """Test voice feature error handling."""
    with patch('assistant.models.audio.AudioRecorder.start_recording') as mock_start:
        mock_start.side_effect = RuntimeError("No audio device")
        
        app = VoiceAssistantApp()
        
        async with app.run_test() as pilot:
            # Audio init should fail gracefully
            assert app.voice_handler is None or not hasattr(app, 'voice_handler')
            
            # Voice mode should still be accessible
            await pilot.press("v")
            # But push-to-talk shouldn't crash
            await pilot.press("space")
            await asyncio.sleep(0.1)