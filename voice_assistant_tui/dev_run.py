#!/usr/bin/env python3
"""Development runner with hot reload for the Voice Assistant TUI."""
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import and run with Textual's development features
if __name__ == "__main__":
    import os
    
    # Enable Textual development mode
    os.environ["TEXTUAL_DEVTOOLS"] = "1"
    
    # Import the app
    from assistant.app import VoiceAssistantApp
    
    # Run with hot reload
    app = VoiceAssistantApp()
    print("🔥 Running in HOT RELOAD mode - changes will auto-refresh!")
    print("🔄 Edit CSS/Python files and see changes instantly")
    print("🛑 Press Ctrl+C to stop")
    app.run()