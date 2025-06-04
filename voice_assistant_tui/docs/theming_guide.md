# Voice Assistant TUI - Theme Creation Guide

## Overview

The Voice Assistant TUI supports a pluggable theming system that allows users to create and install custom themes by uploading simple JSON configuration files. Themes control all visual aspects including colors, spacing, typography, and component styling.

## Theme Architecture

### Theme Components
- **Colors**: Background, text, accent, and component-specific colors
- **Spacing**: Padding, margins, borders, and sizing
- **Typography**: Text styles, font weights, and formatting

### Theme System Features
- **Hot-swappable**: Change themes without restarting
- **Pluggable**: Install custom themes via JSON files
- **Built-in themes**: Dark, Light, and High-contrast themes included
- **CSS generation**: Automatic CSS generation from theme definitions
- **Validation**: Theme validation and error handling

## Creating a Custom Theme

### 1. Theme File Structure

Create a JSON file with the following structure:

```json
{
  "name": "my-awesome-theme",
  "description": "A description of your theme",
  "colors": {
    "primary_bg": "#1e1e1e",
    "secondary_bg": "#2d2d2d",
    "surface_bg": "#3c3c3c",
    "panel_bg": "#404040",
    "primary_text": "#ffffff",
    "secondary_text": "#b3b3b3",
    "muted_text": "#808080",
    "primary_accent": "#007acc",
    "secondary_accent": "#00a0ff",
    "success_color": "#4caf50",
    "warning_color": "#ff9800",
    "error_color": "#f44336",
    "user_message_bg": "#2d4a87",
    "ai_message_bg": "#2d5a2d",
    "message_border": "#555555",
    "input_bg": "#2d2d2d",
    "input_border": "#007acc",
    "input_border_focus": "#00a0ff",
    "status_bg": "#1a1a1a",
    "status_border": "#444444"
  },
  "spacing": {
    "message_padding": "1 2",
    "message_margin": "0 0 1 0",
    "message_border_radius": "1",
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

### 2. Color Properties

#### Background Colors
- `primary_bg`: Main application background
- `secondary_bg`: Secondary background areas
- `surface_bg`: UI component surfaces
- `panel_bg`: Dialog and panel backgrounds

#### Text Colors
- `primary_text`: Main text color
- `secondary_text`: Secondary text color
- `muted_text`: Disabled/muted text color

#### Accent Colors
- `primary_accent`: Primary accent color (buttons, borders)
- `secondary_accent`: Secondary accent color (hover states)
- `success_color`: Success state color (green)
- `warning_color`: Warning state color (orange)
- `error_color`: Error state color (red)

#### Message Container Colors
- `user_message_bg`: User message background
- `ai_message_bg`: AI message background
- `message_border`: Message container borders

#### Interface Colors
- `input_bg`: Input field background
- `input_border`: Input field border
- `input_border_focus`: Input field focus border
- `status_bg`: Status bar background
- `status_border`: Status bar border

### 3. Spacing Properties

#### Message Spacing
- `message_padding`: Internal padding for messages ("top bottom left right")
- `message_margin`: External margin for messages
- `message_border_radius`: Border radius for message containers

#### Input Spacing
- `input_padding`: Internal padding for input fields
- `input_margin`: External margin for input fields
- `input_height`: Height of input fields

#### Layout Spacing
- `status_padding`: Status bar padding
- `status_height`: Status bar height
- `container_padding`: General container padding
- `panel_padding`: Dialog panel padding

### 4. Typography Properties

- `message_text_style`: Text style for messages ("none", "bold", "italic")
- `user_message_text_style`: Text style for user messages
- `ai_message_text_style`: Text style for AI messages
- `status_text_style`: Text style for status text
- `mode_text_style`: Text style for mode indicators
- `accent_text_style`: Text style for accent text

## Installing Custom Themes

### Method 1: Manual Installation

1. Create your theme JSON file (e.g., `my-theme.json`)
2. Place it in the themes directory:
   ```
   ~/.voice-assistant/themes/my-theme.json
   ```
3. Restart the application or use the theme switcher

### Method 2: Using the Application

1. Open Settings (F4)
2. Go to Appearance tab
3. Click "Install Theme"
4. Select your JSON theme file
5. Theme will be automatically installed and available

### Method 3: Command Line Tool

Use the built-in theme management commands:

```bash
# Install a theme
voice-assistant theme install my-theme.json

# List available themes
voice-assistant theme list

# Set active theme
voice-assistant theme set my-theme

# Export current theme
voice-assistant theme export current-theme.json
```

## Theme Development Tools

### Generate Theme Template

Create a starter template for theme development:

```python
from assistant.models.themes import ThemeManager

theme_manager = ThemeManager(config)
theme_manager.create_theme_template("my-theme-template.json")
```

This creates a complete template with all properties and default values.

### Theme Validation

The theme system automatically validates:
- Required properties
- Color format (hex colors)
- Spacing format (CSS-style)
- Typography values

Invalid themes will fall back to the default theme with error messages.

## Built-in Themes

### Dark Theme (default)
- Dark backgrounds with blue accents
- High contrast for readability
- Professional appearance

### Light Theme
- Light backgrounds with clean design
- Suitable for bright environments
- Minimal and clean aesthetic

### High Contrast Theme
- Maximum contrast for accessibility
- Green accents on black background
- WCAG accessibility compliant

## Example Themes

### Cyberpunk Theme
```json
{
  "name": "cyberpunk",
  "description": "Neon cyberpunk theme with electric colors",
  "colors": {
    "primary_bg": "#0a0a0a",
    "secondary_bg": "#1a0a1a",
    "surface_bg": "#2a1a2a",
    "primary_text": "#00ff41",
    "primary_accent": "#ff0080",
    "secondary_accent": "#00ffff",
    "user_message_bg": "#4a004a",
    "ai_message_bg": "#004a4a",
    "input_border": "#ff0080",
    "input_border_focus": "#00ffff"
  }
}
```

### Monokai Theme
```json
{
  "name": "monokai",
  "description": "Inspired by the popular Monokai editor theme",
  "colors": {
    "primary_bg": "#272822",
    "secondary_bg": "#3e3d32",
    "surface_bg": "#49483e",
    "primary_text": "#f8f8f2",
    "primary_accent": "#a6e22e",
    "secondary_accent": "#66d9ef",
    "user_message_bg": "#ae81ff",
    "ai_message_bg": "#fd971f",
    "input_border": "#a6e22e"
  }
}
```

### Solarized Dark Theme
```json
{
  "name": "solarized-dark",
  "description": "Solarized dark color scheme",
  "colors": {
    "primary_bg": "#002b36",
    "secondary_bg": "#073642",
    "surface_bg": "#586e75",
    "primary_text": "#839496",
    "primary_accent": "#268bd2",
    "secondary_accent": "#2aa198",
    "user_message_bg": "#6c71c4",
    "ai_message_bg": "#859900",
    "success_color": "#859900",
    "warning_color": "#b58900",
    "error_color": "#dc322f"
  }
}
```

## Advanced Customization

### Dynamic Theming

Themes can be switched at runtime:

```python
# Switch theme
app.theme_manager.set_theme("cyberpunk")
app._apply_theme()
app.refresh()
```

### Theme Variables

Themes support CSS custom properties for advanced styling:

```css
/* Generated CSS includes theme variables */
:root {
  --primary-bg: #1e1e1e;
  --primary-text: #ffffff;
  --primary-accent: #007acc;
}
```

### Component-Specific Styling

Override specific component styles in your theme:

```json
{
  "custom_css": {
    "CommandPalette": "border: thick $primary_accent; box-shadow: 0 4px 8px rgba(0,0,0,0.3);",
    "MessageContainer": "border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);"
  }
}
```

## Troubleshooting

### Common Issues

1. **Theme not loading**: Check JSON syntax and file placement
2. **Colors not appearing**: Ensure hex color format (#rrggbb)
3. **Spacing issues**: Use CSS-style spacing ("1 2" for "1px 2px")
4. **Theme reverts**: Invalid theme falls back to default

### Debug Mode

Enable theme debugging:

```bash
VOICE_ASSISTANT_DEBUG_THEMES=1 voice-assistant
```

This shows detailed theme loading and CSS generation information.

## Contributing Themes

### Sharing Your Themes

1. Test your theme thoroughly
2. Include screenshots
3. Document any special features
4. Submit to the community themes repository

### Theme Guidelines

- Use semantic color names
- Ensure good contrast ratios
- Test with different content types
- Consider accessibility requirements
- Document color choices

## Theme API Reference

### ThemeManager Class

```python
class ThemeManager:
    def get_available_themes() -> Dict[str, str]
    def set_theme(name: str) -> bool
    def install_theme(path: Path) -> bool
    def export_theme(name: str, path: Path) -> bool
    def get_theme_css(name: str = None) -> str
```

### Theme Class

```python
@dataclass
class Theme:
    name: str
    description: str
    colors: ThemeColors
    spacing: ThemeSpacing
    typography: ThemeTypography
    
    def to_css() -> str
```

## Theme Configuration

### Default Theme Location
```
~/.voice-assistant/themes/
```

### Theme File Naming
- Use lowercase with hyphens: `my-theme.json`
- Avoid spaces and special characters
- Use descriptive names

### Theme Metadata
- `name`: Unique identifier (required)
- `description`: User-friendly description (required)
- `author`: Theme creator (optional)
- `version`: Theme version (optional)
- `url`: Theme homepage (optional)

---

**Happy Theming!** 🎨

Create beautiful, personalized themes for your Voice Assistant TUI experience. Share your creations with the community and enjoy a truly customized interface.