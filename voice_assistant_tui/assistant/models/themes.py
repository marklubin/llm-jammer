"""Theme management system for the voice assistant."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .config import Config


@dataclass
class ThemeColors:
    """Theme color definitions."""
    # Background colors - Much lighter default theme
    primary_bg: str = "#f5f5f5"
    secondary_bg: str = "#ffffff"
    surface_bg: str = "#e8e8e8"
    panel_bg: str = "#f0f0f0"

    # Text colors
    primary_text: str = "#2c2c2c"
    secondary_text: str = "#555555"
    muted_text: str = "#777777"

    # Accent colors
    primary_accent: str = "#007acc"
    secondary_accent: str = "#0066cc"
    success_color: str = "#4caf50"
    warning_color: str = "#ff9800"
    error_color: str = "#f44336"

    # Message container colors
    user_message_bg: str = "#e3f2fd"
    ai_message_bg: str = "#f1f8e9"
    message_border: str = "#cccccc"

    # Input and interface
    input_bg: str = "#ffffff"
    input_border: str = "#007acc"
    input_border_focus: str = "#0066cc"

    # Status bar
    status_bg: str = "#eeeeee"
    status_border: str = "#cccccc"


@dataclass
class ThemeSpacing:
    """Theme spacing and sizing definitions."""
    # Message containers
    message_padding: str = "1 2"
    message_margin: str = "0 0 1 0"

    # Input areas
    input_padding: str = "1 2"
    input_margin: str = "0 1"
    input_height: str = "3"

    # Status bar
    status_padding: str = "0 2"
    status_height: str = "3"

    # General spacing
    container_padding: str = "1"
    panel_padding: str = "2"


@dataclass
class ThemeTypography:
    """Theme typography definitions."""
    # Text styles
    message_text_style: str = "none"
    user_message_text_style: str = "bold"
    ai_message_text_style: str = "none"

    # Status and UI text
    status_text_style: str = "none"
    mode_text_style: str = "bold"
    accent_text_style: str = "bold"


@dataclass
class Theme:
    """Complete theme definition."""
    name: str
    description: str
    colors: ThemeColors
    spacing: ThemeSpacing
    typography: ThemeTypography

    def to_css(self) -> str:
        """Generate CSS from theme definition."""
        css = f"""
/* Theme: {self.name} - {self.description} */

/* Root colors */
Screen {{
    background: {self.colors.primary_bg};
    color: {self.colors.primary_text};
}}

/* Main container */
#main-container {{
    height: 100%;
    width: 100%;
    background: {self.colors.primary_bg};
    padding: {self.spacing.container_padding};
}}

/* Chat container */
#chat-container {{
    height: 1fr;
    background: {self.colors.primary_bg};
    padding: {self.spacing.container_padding};
}}

/* Message containers */
.message {{
    background: {self.colors.surface_bg};
    border: solid {self.colors.message_border};
    padding: {self.spacing.message_padding};
    margin: {self.spacing.message_margin};
    text-style: {self.typography.message_text_style};
}}

.message-user {{
    background: {self.colors.user_message_bg};
    color: {self.colors.primary_text};
    text-align: right;
    text-style: {self.typography.user_message_text_style};
    dock: right;
    width: 80%;
}}

.message-ai {{
    background: {self.colors.ai_message_bg};
    color: {self.colors.primary_text};
    text-align: left;
    text-style: {self.typography.ai_message_text_style};
    dock: left;
    width: 80%;
}}

/* Input styling */
#chat-input {{
    background: {self.colors.input_bg};
    border: solid {self.colors.input_border};
    color: {self.colors.primary_text};
    height: {self.spacing.input_height};
    padding: {self.spacing.input_padding};
    margin: {self.spacing.input_margin};
}}

#chat-input:focus {{
    border: solid {self.colors.input_border_focus};
}}

/* Status bar */
StatusBar {{
    background: {self.colors.status_bg};
    color: {self.colors.secondary_text};
    border-top: solid {self.colors.status_border};
    height: {self.spacing.status_height};
    padding: {self.spacing.status_padding};
    dock: bottom;
}}

StatusBar Label {{
    margin: 0 1;
    text-style: {self.typography.status_text_style};
}}

#mode-indicator {{
    color: {self.colors.primary_accent};
    text-style: {self.typography.mode_text_style};
}}

#status-text {{
    color: {self.colors.warning_color};
    margin: 0 2;
}}

#key-hints {{
    dock: right;
    color: {self.colors.muted_text};
}}

/* Voice recording indicator */
VoiceRecordingIndicator {{
    height: 3;
    background: {self.colors.panel_bg};
    border: solid {self.colors.message_border};
    padding: 1;
    text-align: center;
    margin: 0 0 1 0;
}}

VoiceRecordingIndicator.recording {{
    background: {self.colors.error_color};
    color: {self.colors.primary_text};
    text-style: bold;
}}

VoiceRecordingIndicator.transcribing {{
    background: {self.colors.warning_color};
    color: {self.colors.primary_text};
    text-style: bold;
}}

VoiceRecordingIndicator.ready {{
    background: {self.colors.success_color};
    color: {self.colors.primary_text};
    text-style: bold;
}}

/* Panels and dialogs */
.panel {{
    background: {self.colors.panel_bg};
    border: thick {self.colors.primary_accent};
    padding: {self.spacing.panel_padding};
}}

/* Buttons */
Button {{
    background: {self.colors.surface_bg};
    color: {self.colors.primary_text};
    border: solid {self.colors.message_border};
    margin: 0 1;
}}

Button:hover {{
    background: {self.colors.secondary_accent};
}}

Button.primary {{
    background: {self.colors.primary_accent};
    color: {self.colors.primary_text};
}}

/* Command palette */
CommandPalette {{
    background: {self.colors.panel_bg};
    border: thick {self.colors.primary_accent};
}}

CommandItem {{
    padding: 0 1;
    height: 1;
}}

CommandItem:hover {{
    background: {self.colors.secondary_accent};
    color: {self.colors.primary_text};
}}

CommandItem.selected {{
    background: {self.colors.primary_accent};
    color: {self.colors.primary_text};
}}

/* Settings panel */
TabbedContent {{
    background: {self.colors.surface_bg};
}}

TabPane {{
    background: {self.colors.surface_bg};
    padding: 2;
}}

Input {{
    background: {self.colors.input_bg};
    border: solid {self.colors.input_border};
    color: {self.colors.primary_text};
    padding: 0 1;
}}

Input:focus {{
    border: solid {self.colors.input_border_focus};
}}

Select {{
    background: {self.colors.input_bg};
    border: solid {self.colors.input_border};
    color: {self.colors.primary_text};
}}

/* Log viewer */
DataTable {{
    background: {self.colors.surface_bg};
}}

"""
        return css.strip()


class ThemeManager:
    """Manages themes for the application."""

    def __init__(self, config: Config):
        self.config = config
        self.themes_dir = Path.home() / ".voice-assistant" / "themes"
        self.themes_dir.mkdir(parents=True, exist_ok=True)

        self.current_theme: Theme | None = None
        self.available_themes: dict[str, Theme] = {}

        self._load_builtin_themes()
        self._load_custom_themes()
        self._set_current_theme()

    def _load_builtin_themes(self) -> None:
        """Load built-in themes."""
        # Dark theme (default)
        dark_theme = Theme(
            name="dark",
            description="Dark theme with blue accents",
            colors=ThemeColors(),
            spacing=ThemeSpacing(),
            typography=ThemeTypography()
        )
        self.available_themes["dark"] = dark_theme

        # Light theme
        light_colors = ThemeColors(
            primary_bg="#ffffff",
            secondary_bg="#f5f5f5",
            surface_bg="#e8e8e8",
            panel_bg="#f0f0f0",
            primary_text="#1e1e1e",
            secondary_text="#404040",
            muted_text="#808080",
            user_message_bg="#e3f2fd",
            ai_message_bg="#f1f8e9",
            message_border="#cccccc",
            input_bg="#ffffff",
            input_border="#007acc",
            input_border_focus="#0056b3",
            status_bg="#f8f9fa",
            status_border="#dee2e6"
        )

        light_theme = Theme(
            name="light",
            description="Light theme with clean design",
            colors=light_colors,
            spacing=ThemeSpacing(),
            typography=ThemeTypography()
        )
        self.available_themes["light"] = light_theme

        # High contrast theme
        contrast_colors = ThemeColors(
            primary_bg="#000000",
            secondary_bg="#111111",
            surface_bg="#222222",
            panel_bg="#333333",
            primary_text="#ffffff",
            secondary_text="#cccccc",
            muted_text="#999999",
            primary_accent="#00ff00",
            secondary_accent="#00cc00",
            user_message_bg="#003300",
            ai_message_bg="#000033",
            message_border="#666666",
            input_border="#00ff00",
            input_border_focus="#00cc00",
            status_bg="#000000",
            status_border="#666666"
        )

        contrast_theme = Theme(
            name="high-contrast",
            description="High contrast theme for accessibility",
            colors=contrast_colors,
            spacing=ThemeSpacing(),
            typography=ThemeTypography()
        )
        self.available_themes["high-contrast"] = contrast_theme

    def _load_custom_themes(self) -> None:
        """Load custom themes from the themes directory."""
        for theme_file in self.themes_dir.glob("*.json"):
            try:
                with open(theme_file) as f:
                    theme_data = json.load(f)

                theme = self._parse_theme_data(theme_data)
                if theme:
                    self.available_themes[theme.name] = theme

            except Exception:
                # Silently ignore invalid theme files
                pass

    def _parse_theme_data(self, data: dict[str, Any]) -> Theme | None:
        """Parse theme data from JSON."""
        try:
            # Extract theme metadata
            name = data.get("name", "unknown")
            description = data.get("description", "Custom theme")

            # Parse colors
            colors_data = data.get("colors", {})
            colors = ThemeColors(**colors_data)

            # Parse spacing
            spacing_data = data.get("spacing", {})
            spacing = ThemeSpacing(**spacing_data)

            # Parse typography
            typography_data = data.get("typography", {})
            typography = ThemeTypography(**typography_data)

            return Theme(
                name=name,
                description=description,
                colors=colors,
                spacing=spacing,
                typography=typography
            )

        except Exception as e:
            print(f"Failed to parse theme data: {e}")
            return None

    def _set_current_theme(self) -> None:
        """Set the current theme based on config."""
        theme_name = getattr(self.config.appearance, 'theme', 'dark')
        self.current_theme = self.available_themes.get(theme_name, self.available_themes["dark"])

    def get_current_theme(self) -> Theme:
        """Get the current active theme."""
        return self.current_theme or self.available_themes["dark"]

    def set_theme(self, theme_name: str) -> bool:
        """Set the active theme."""
        if theme_name in self.available_themes:
            self.current_theme = self.available_themes[theme_name]
            # Update config
            if hasattr(self.config.appearance, 'theme'):
                self.config.appearance.theme = theme_name
            return True
        return False

    def get_available_themes(self) -> dict[str, str]:
        """Get available themes with their descriptions."""
        return {name: theme.description for name, theme in self.available_themes.items()}

    def get_theme_css(self, theme_name: str | None = None) -> str:
        """Get CSS for a specific theme or current theme."""
        if theme_name and theme_name in self.available_themes:
            theme = self.available_themes[theme_name]
        else:
            theme = self.get_current_theme()

        return theme.to_css()

    def install_theme(self, theme_path: Path) -> bool:
        """Install a theme from a file."""
        try:
            with open(theme_path) as f:
                theme_data = json.load(f)

            theme = self._parse_theme_data(theme_data)
            if not theme:
                return False

            # Save to themes directory
            output_path = self.themes_dir / f"{theme.name}.json"
            with open(output_path, 'w') as f:
                json.dump(theme_data, f, indent=2)

            # Add to available themes
            self.available_themes[theme.name] = theme
            return True

        except Exception as e:
            print(f"Failed to install theme: {e}")
            return False

    def export_theme(self, theme_name: str, output_path: Path) -> bool:
        """Export a theme to a file."""
        if theme_name not in self.available_themes:
            return False

        try:
            theme = self.available_themes[theme_name]
            theme_data = {
                "name": theme.name,
                "description": theme.description,
                "colors": asdict(theme.colors),
                "spacing": asdict(theme.spacing),
                "typography": asdict(theme.typography)
            }

            with open(output_path, 'w') as f:
                json.dump(theme_data, f, indent=2)

            return True

        except Exception as e:
            print(f"Failed to export theme: {e}")
            return False

    def create_theme_template(self, output_path: Path) -> bool:
        """Create a theme template file for customization."""
        try:
            template = Theme(
                name="custom-theme",
                description="My custom theme",
                colors=ThemeColors(),
                spacing=ThemeSpacing(),
                typography=ThemeTypography()
            )

            template_data = {
                "name": template.name,
                "description": template.description,
                "colors": asdict(template.colors),
                "spacing": asdict(template.spacing),
                "typography": asdict(template.typography)
            }

            with open(output_path, 'w') as f:
                json.dump(template_data, f, indent=2)

            return True

        except Exception as e:
            print(f"Failed to create theme template: {e}")
            return False
