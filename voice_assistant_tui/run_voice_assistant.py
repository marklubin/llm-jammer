#!/usr/bin/env python3
"""Clean startup script for the Voice Assistant TUI."""
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from assistant.app import main

if __name__ == "__main__":
    try:
        print("Starting Voice Assistant TUI...")
        print("Controls:")
        print("  - Type messages and press Enter to chat")
        print("  - Press Shift+Shift for voice input")
        print("  - Press Ctrl+P for command palette")
        print("  - Press F4 for settings")
        print("  - Press Ctrl+C to quit")
        print("\nStarting app...\n")
        
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)