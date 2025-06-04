"""End-to-end tests for settings and configuration."""
import asyncio
from unittest.mock import patch

import pytest

from assistant.app import VoiceAssistantApp
from assistant.models.config import Config


@pytest.mark.asyncio
async def test_open_settings_panel():
    """Test opening settings panel."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Open settings with F4
        await pilot.press("f4")
        await asyncio.sleep(0.1)
        
        # Should have settings panel
        assert len(app.screen_stack) > 1
        
        # Close with cancel
        await pilot.press("tab")  # Navigate to buttons
        await pilot.press("tab")
        await pilot.press("enter")  # Cancel button
        await asyncio.sleep(0.1)
        
        # Should be back to main screen
        assert len(app.screen_stack) == 1


@pytest.mark.asyncio
async def test_save_settings():
    """Test saving settings."""
    with patch('assistant.models.config.Config.save') as mock_save:
        app = VoiceAssistantApp()
        
        async with app.run_test() as pilot:
            # Open settings
            await pilot.press("f4")
            await asyncio.sleep(0.1)
            
            # Change a value (profile name)
            await pilot.press("tab")  # Navigate to input
            await pilot.press("ctrl+a")  # Select all
            await pilot.press("t", "e", "s", "t")
            
            # Save
            await pilot.press("tab")  # Navigate to save button
            await pilot.press("enter")
            await asyncio.sleep(0.1)
            
            # Settings should be saved
            assert mock_save.called


@pytest.mark.asyncio
async def test_settings_via_command_palette():
    """Test opening settings via command palette."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Open command palette
        await pilot.press("ctrl+p")
        await asyncio.sleep(0.1)
        
        # Search for settings
        await pilot.press("s", "e", "t", "t")
        await asyncio.sleep(0.1)
        
        # Open settings
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        # Should have settings panel
        assert len(app.screen_stack) > 1


@pytest.mark.asyncio
async def test_log_viewer():
    """Test log viewer functionality."""
    app = VoiceAssistantApp()
    
    async with app.run_test() as pilot:
        # Add some messages first
        await pilot.press("m", "s", "g", "1")
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        await pilot.press("m", "s", "g", "2")
        await pilot.press("enter")
        await asyncio.sleep(0.1)
        
        # Open log viewer
        await pilot.press("f3")
        await asyncio.sleep(0.1)
        
        # Should have log viewer
        assert len(app.screen_stack) > 1
        
        # Close log viewer
        await pilot.press("escape")
        await asyncio.sleep(0.1)
        
        # Should be back to main screen
        assert len(app.screen_stack) == 1