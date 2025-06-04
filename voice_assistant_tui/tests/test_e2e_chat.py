"""End-to-end tests for chat functionality."""
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from textual.pilot import Pilot

from assistant.app import VoiceAssistantApp
from assistant.models.types import AppMode


@pytest.mark.asyncio
async def test_basic_chat_flow():
    """Test basic chat interaction flow."""
    # Mock the LLM client
    with patch('assistant.models.llm_client.AsyncOpenAI') as mock_openai:
        # Setup mock response
        mock_stream = AsyncMock()
        mock_chunk = MagicMock()
        mock_chunk.choices = [MagicMock()]
        mock_chunk.choices[0].delta.content = "Hello! How can I help you?"
        
        async def mock_stream_gen():
            yield mock_chunk
        
        mock_stream.__aiter__.return_value = mock_stream_gen()
        mock_openai.return_value.chat.completions.create.return_value = mock_stream
        
        app = VoiceAssistantApp()
        
        async with app.run_test() as pilot:
            # Verify initial state
            assert app.mode == AppMode.CHAT
            
            # Type a message
            await pilot.press("h", "e", "l", "l", "o")
            await pilot.press("enter")
            
            # Wait for response
            await asyncio.sleep(0.5)
            
            # Check that message was added
            chat_view = app.chat_view
            messages = list(chat_view.query(".message").results())
            
            # Should have welcome + user message + AI response
            assert len(messages) >= 2


@pytest.mark.asyncio
async def test_mode_switching():
    """Test switching between different modes."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Start in CHAT mode
        assert app.mode == AppMode.CHAT
        
        # Switch to COMMAND mode
        await pilot.press("escape")
        assert app.mode == AppMode.COMMAND
        
        # Switch to VOICE mode
        await pilot.press("v")
        assert app.mode == AppMode.VOICE_LIVE
        
        # Switch back to CHAT
        await pilot.press("i")
        assert app.mode == AppMode.CHAT


@pytest.mark.asyncio
async def test_command_palette():
    """Test command palette functionality."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Open command palette
        await pilot.press("ctrl+p")
        await asyncio.sleep(0.1)
        
        # Should have command palette screen
        assert len(app.screen_stack) > 1
        
        # Type to search
        await pilot.press("c", "h", "a", "t")
        await asyncio.sleep(0.1)
        
        # Select first item
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        # Should be back to main screen
        assert len(app.screen_stack) == 1


@pytest.mark.asyncio
async def test_tts_command():
    """Test /tts command functionality."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Type /tts command
        await pilot.press("/", "t", "t", "s")
        await pilot.press("enter")
        
        # TTS should toggle
        # Note: Actual TTS state depends on initialization
        
        # Type /tts on
        await pilot.press("/", "t", "t", "s", " ", "o", "n")
        await pilot.press("enter")
        
        # Type /tts off
        await pilot.press("/", "t", "t", "s", " ", "o", "f", "f")
        await pilot.press("enter")


@pytest.mark.asyncio
async def test_clear_chat():
    """Test clearing chat functionality."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Add a message
        await pilot.press("t", "e", "s", "t")
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        # Open command palette
        await pilot.press("ctrl+p")
        await asyncio.sleep(0.1)
        
        # Search for clear
        await pilot.press("c", "l", "e", "a", "r")
        await asyncio.sleep(0.1)
        
        # Execute clear command
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        # Chat should be cleared
        messages = list(app.chat_view.query(".message").results())
        # Should only have the "chat cleared" message
        assert any("cleared" in str(msg.renderable).lower() for msg in messages)


@pytest.mark.asyncio
async def test_history_persistence():
    """Test that chat history is persisted."""
    with patch('assistant.models.history.ChatSession.save') as mock_save:
        app = VoiceAssistantApp()
        
        async with app.run_test() as pilot:
            # Send a message
            await pilot.press("t", "e", "s", "t")
            await pilot.press("enter")
            await asyncio.sleep(0.1)
            
            # History should be saved
            assert mock_save.called