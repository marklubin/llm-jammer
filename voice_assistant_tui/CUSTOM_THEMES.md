# Custom Theme Creation Guide

## Creating Your Own Theme

### 1. Theme File Structure
Create a JSON file in `themes/examples/` or `~/.voice-assistant/themes/` with this structure:

```json
{
  "name": "my-custom-theme",
  "description": "My awesome custom theme",
  "colors": {
    "primary_bg": "#your-background-color",
    "secondary_bg": "#your-secondary-bg",
    "surface_bg": "#your-surface-color",
    "panel_bg": "#your-panel-color",
    
    "primary_text": "#your-text-color",
    "secondary_text": "#your-secondary-text",
    "muted_text": "#your-muted-text",
    
    "primary_accent": "#your-accent-color",
    "secondary_accent": "#your-secondary-accent",
    "success_color": "#green-color",
    "warning_color": "#yellow-color", 
    "error_color": "#red-color",
    
    "user_message_bg": "#your-user-message-bg",
    "ai_message_bg": "#your-ai-message-bg",
    "message_border": "#your-message-border",
    
    "input_bg": "#your-input-bg",
    "input_border": "#your-input-border",
    "input_border_focus": "#your-focus-border",
    
    "status_bg": "#your-status-bg",
    "status_border": "#your-status-border"
  },
  "spacing": {
    "message_padding": "1 2",
    "message_margin": "0 0 1 0",
    "input_padding": "1 2",
    "input_margin": "0 1",
    "input_height": "3",
    "status_padding": "0 2",
    "status_height": "3",
    "container_padding": "1",
    "panel_padding": "2"
  },
  "typography": {
    "message_text_style": "none",
    "user_message_text_style": "bold",
    "ai_message_text_style": "none",
    "status_text_style": "none",
    "mode_text_style": "bold",
    "accent_text_style": "bold"
  }
}
```

### 2. Example Themes

#### Light Professional Theme
```json
{
  "name": "light-pro",
  "description": "Clean professional light theme",
  "colors": {
    "primary_bg": "#ffffff",
    "secondary_bg": "#f8f9fa",
    "surface_bg": "#e9ecef",
    "panel_bg": "#dee2e6",
    "primary_text": "#212529",
    "secondary_text": "#495057",
    "muted_text": "#6c757d",
    "primary_accent": "#0d6efd",
    "secondary_accent": "#6610f2",
    "success_color": "#198754",
    "warning_color": "#ffc107",
    "error_color": "#dc3545",
    "user_message_bg": "#e3f2fd",
    "ai_message_bg": "#f1f8e9",
    "message_border": "#dee2e6",
    "input_bg": "#ffffff",
    "input_border": "#0d6efd",
    "input_border_focus": "#6610f2",
    "status_bg": "#f8f9fa",
    "status_border": "#dee2e6"
  }
}
```

#### Dark Ocean Theme
```json
{
  "name": "dark-ocean",
  "description": "Deep ocean dark theme",
  "colors": {
    "primary_bg": "#0f172a",
    "secondary_bg": "#1e293b",
    "surface_bg": "#334155",
    "panel_bg": "#475569",
    "primary_text": "#f1f5f9",
    "secondary_text": "#cbd5e1",
    "muted_text": "#94a3b8",
    "primary_accent": "#0ea5e9",
    "secondary_accent": "#06b6d4",
    "success_color": "#10b981",
    "warning_color": "#f59e0b",
    "error_color": "#ef4444",
    "user_message_bg": "#1e40af",
    "ai_message_bg": "#059669",
    "message_border": "#475569",
    "input_bg": "#1e293b",
    "input_border": "#0ea5e9",
    "input_border_focus": "#06b6d4",
    "status_bg": "#0f172a",
    "status_border": "#334155"
  }
}
```

### 3. Installing Your Theme

1. Save your theme file as `themes/examples/my-theme.json`
2. Restart the app
3. Press `Ctrl+P` to open command palette
4. Look for "Switch to [your-theme-name]" command
5. Or use F4 settings to select themes

### 4. Theme Directory Locations

- **Project themes**: `themes/examples/`
- **User themes**: `~/.voice-assistant/themes/`
- **System will scan both locations**

### 5. Color Tips

- Use hex colors like `#ff0000` or `#rgb` format
- Test readability: ensure good contrast between text and background
- Message colors should be distinct but not jarring
- Input fields need high contrast for visibility

### 6. Spacing Units

- Numbers are in terminal cells (1 = 1 character height/width)
- Format: `"top right bottom left"` or `"vertical horizontal"`
- Examples: `"1 2"` = 1 top/bottom, 2 left/right

### 7. Text Styles

- `"none"` - normal text
- `"bold"` - bold text  
- `"italic"` - italic text
- `"underline"` - underlined text