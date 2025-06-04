# 🔥 Hot Reload Development Mode

## Quick Start

### Option 1: Using Textual Dev Tools (Recommended)
```bash
# Dev tools are now installed! Run in hot reload mode:
uv run textual run assistant.app:VoiceAssistantApp --dev
```

### Option 2: Using our custom dev runner
```bash
# Run the custom dev runner
uv run python dev_run.py
```

### Option 3: Using textual console for debugging
```bash
# Terminal 1: Start the console (for debugging)
uv run textual console

# Terminal 2: Run the app with console logging
uv run textual run assistant.app:VoiceAssistantApp --dev
```

## What Hot Reload Does

✅ **CSS Changes**: Edit any `.py` file with `DEFAULT_CSS` and see changes instantly
✅ **Theme Changes**: Modify theme JSON files and reload 
✅ **Code Changes**: Some Python changes auto-reload
✅ **Debug Console**: See logs and debug info in real-time

## Files You Can Edit Live

### CSS Styling
- `assistant/ui/views/chat_view.py` - Chat interface styling
- `assistant/ui/widgets/message_container.py` - Message bubble styling  
- `assistant/ui/widgets/status_bar.py` - Status bar styling
- `assistant/app.py` - Main app CSS

### Themes
- `themes/examples/*.json` - Edit any theme file
- `assistant/models/themes.py` - Theme system code

### UI Components
- `assistant/ui/views/*.py` - All view components
- `assistant/ui/widgets/*.py` - All widget components

## Live Development Workflow

1. **Start hot reload**: `uv run textual run assistant.app:VoiceAssistantApp --dev`
2. **Edit files**: Make changes to any CSS or Python file
3. **See changes**: App automatically reloads on file save
4. **Debug**: Check terminal for any errors

## Pro Tips

- **CSS Priority**: Use `!important` to override theme styles
- **Theme Testing**: Switch themes with Ctrl+P command palette
- **Error Recovery**: If app crashes, it will auto-restart on next save
- **Multiple Windows**: Run app in one terminal, edit in another

## Example Live CSS Edit

Edit `assistant/ui/views/chat_view.py`:
```python
#chat-input {
    border: thick blue !important;  # Change to any color
    background: yellow !important;  # Instant visual feedback
}
```

Save the file and see immediate changes! 🔥