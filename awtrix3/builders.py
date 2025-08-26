"""App builder DSL for AWTRIX3."""

from typing import Any, Dict, List, Optional, Union

from .utils import ColorType, color, fragments, safe_chart


class App:
    """Fluent builder for AWTRIX3 custom app payloads."""
    
    def __init__(self) -> None:
        self._payload: Dict[str, Any] = {}
    
    def build(self) -> Dict[str, Any]:
        """Build and return the final payload."""
        return self._payload.copy()
    
    # Text and display methods
    def text(self, text: str) -> "App":
        """Set the main text to display."""
        self._payload["text"] = text
        return self
    
    def text_fragments(self, text_fragments: List[Dict[str, Any]]) -> "App":
        """Set colored text fragments."""
        self._payload["text"] = fragments(text_fragments)
        return self
    
    def icon(self, icon_id: str) -> "App":
        """Set the icon ID or base64 image data."""
        self._payload["icon"] = icon_id
        return self
    
    def center(self, enabled: bool = True) -> "App":
        """Center short, non-scrollable text."""
        self._payload["center"] = enabled
        return self
    
    def no_scroll(self, enabled: bool = True) -> "App":
        """Disable text scrolling."""
        self._payload["noScroll"] = enabled
        return self
    
    def scroll_speed(self, speed: int) -> "App":
        """Set scroll speed as percentage of original."""
        self._payload["scrollSpeed"] = speed
        return self
    
    def text_color(self, color_val: ColorType) -> "App":
        """Set text color."""
        self._payload["color"] = color(color_val)
        return self
    
    def background(self, color_val: ColorType) -> "App":
        """Set background color."""
        self._payload["background"] = color(color_val)
        return self
    
    def text_case(self, case: int) -> "App":
        """Set text case: 0=global, 1=uppercase, 2=as sent."""
        self._payload["textCase"] = case
        return self
    
    def top_text(self, enabled: bool = True) -> "App":
        """Draw text on top."""
        self._payload["topText"] = enabled
        return self
    
    def text_offset(self, offset: int) -> "App":
        """Set x-position offset for text."""
        self._payload["textOffset"] = offset
        return self
    
    def pos(self, position: int) -> "App":
        """Set position in app loop (experimental)."""
        self._payload["pos"] = position
        return self
    
    def duration(self, seconds: int) -> "App":
        """Set how long the app should be displayed."""
        self._payload["duration"] = seconds
        return self
    
    def repeat(self, times: int) -> "App":
        """Set how many times text should scroll (-1 for infinite)."""
        self._payload["repeat"] = times
        return self
    
    # Effects and styling
    def rainbow(self, enabled: bool = True) -> "App":
        """Enable rainbow text effect."""
        self._payload["rainbow"] = enabled
        return self
    
    def gradient(self, colors: List[ColorType]) -> "App":
        """Set gradient colors for text."""
        self._payload["gradient"] = [color(c) for c in colors]
        return self
    
    def blink_text(self, interval_ms: int) -> "App":
        """Make text blink with given interval."""
        self._payload["blinkText"] = interval_ms
        return self
    
    def fade_text(self, interval_ms: int) -> "App":
        """Make text fade with given interval."""
        self._payload["fadeText"] = interval_ms
        return self
    
    def effect(self, name: str, settings: Optional[Dict[str, Any]] = None) -> "App":
        """Set background effect."""
        self._payload["effect"] = name
        if settings:
            self._payload["effectSettings"] = settings
        return self
    
    def overlay(self, name: str) -> "App":
        """Set effect overlay."""
        self._payload["overlay"] = name
        return self
    
    # Widgets
    def progress(self, value: int, color_val: Optional[ColorType] = None, 
                background: Optional[ColorType] = None) -> "App":
        """Add progress bar (0-100)."""
        self._payload["progress"] = max(0, min(100, value))
        if color_val is not None:
            self._payload["progressC"] = color(color_val)
        if background is not None:
            self._payload["progressBC"] = color(background)
        return self
    
    def bar(self, values: List[Union[int, float]], with_icon: Optional[bool] = None,
           autoscale: bool = True, color_val: Optional[ColorType] = None,
           background: Optional[ColorType] = None) -> "App":
        """Add bar chart."""
        has_icon = with_icon if with_icon is not None else "icon" in self._payload
        self._payload["bar"] = safe_chart(values, with_icon=has_icon)
        self._payload["autoscale"] = autoscale
        if color_val is not None:
            self._payload["color"] = color(color_val)
        if background is not None:
            self._payload["barBC"] = color(background)
        return self
    
    def line(self, values: List[Union[int, float]], with_icon: Optional[bool] = None,
            autoscale: bool = True, color_val: Optional[ColorType] = None) -> "App":
        """Add line chart."""
        has_icon = with_icon if with_icon is not None else "icon" in self._payload
        self._payload["line"] = safe_chart(values, with_icon=has_icon)
        self._payload["autoscale"] = autoscale
        if color_val is not None:
            self._payload["color"] = color(color_val)
        return self
    
    # Drawing commands
    def draw_dp(self, x: int, y: int, color_val: ColorType) -> "App":
        """Draw pixel at (x, y)."""
        self._ensure_draw_array()
        self._payload["draw"].append({"dp": [x, y, color(color_val)]})
        return self
    
    def draw_dl(self, x0: int, y0: int, x1: int, y1: int, color_val: ColorType) -> "App":
        """Draw line from (x0, y0) to (x1, y1)."""
        self._ensure_draw_array()
        self._payload["draw"].append({"dl": [x0, y0, x1, y1, color(color_val)]})
        return self
    
    def draw_dr(self, x: int, y: int, w: int, h: int, color_val: ColorType) -> "App":
        """Draw rectangle at (x, y) with width w and height h."""
        self._ensure_draw_array()
        self._payload["draw"].append({"dr": [x, y, w, h, color(color_val)]})
        return self
    
    def draw_df(self, x: int, y: int, w: int, h: int, color_val: ColorType) -> "App":
        """Draw filled rectangle at (x, y) with width w and height h."""
        self._ensure_draw_array()
        self._payload["draw"].append({"df": [x, y, w, h, color(color_val)]})
        return self
    
    def draw_dc(self, x: int, y: int, r: int, color_val: ColorType) -> "App":
        """Draw circle at (x, y) with radius r."""
        self._ensure_draw_array()
        self._payload["draw"].append({"dc": [x, y, r, color(color_val)]})
        return self
    
    def draw_dfc(self, x: int, y: int, r: int, color_val: ColorType) -> "App":
        """Draw filled circle at (x, y) with radius r."""
        self._ensure_draw_array()
        self._payload["draw"].append({"dfc": [x, y, r, color(color_val)]})
        return self
    
    def draw_dt(self, x: int, y: int, text: str, color_val: ColorType) -> "App":
        """Draw text at (x, y)."""
        self._ensure_draw_array()
        self._payload["draw"].append({"dt": [x, y, text, color(color_val)]})
        return self
    
    def draw_db(self, x: int, y: int, w: int, h: int, bitmap: List[int]) -> "App":
        """Draw RGB888 bitmap at (x, y) with size (w, h)."""
        self._ensure_draw_array()
        self._payload["draw"].append({"db": [x, y, w, h, bitmap]})
        return self
    
    # Lifecycle
    def lifetime(self, seconds: int, mode: int = 0) -> "App":
        """Set app lifetime in seconds. Mode: 0=delete, 1=mark stale."""
        self._payload["lifetime"] = seconds
        self._payload["lifetimeMode"] = mode
        return self
    
    def save(self, enabled: bool = True) -> "App":
        """Save app to flash (avoid for high-frequency updates)."""
        self._payload["save"] = enabled
        return self
    
    # Icon behavior
    def push_icon(self, mode: int) -> "App":
        """Set icon movement: 0=static, 1=move once, 2=move with scroll."""
        self._payload["pushIcon"] = mode
        return self
    
    def _ensure_draw_array(self) -> None:
        """Ensure draw array exists in payload."""
        if "draw" not in self._payload:
            self._payload["draw"] = []


class Notification(App):
    """Builder for AWTRIX3 notifications (extends App with notification-specific methods)."""
    
    def hold(self, enabled: bool = True) -> "Notification":
        """Hold notification until dismissed."""
        self._payload["hold"] = enabled
        return self
    
    def sound(self, sound_name: str) -> "Notification":
        """Play sound from MELODIES folder or MP3 number."""
        self._payload["sound"] = sound_name
        return self
    
    def rtttl(self, rtttl_string: str) -> "Notification":
        """Play RTTTL sound string."""
        self._payload["rtttl"] = rtttl_string
        return self
    
    def loop_sound(self, enabled: bool = True) -> "Notification":
        """Loop sound while notification is active."""
        self._payload["loopSound"] = enabled
        return self
    
    def stack(self, enabled: bool = True) -> "Notification":
        """Enable notification stacking."""
        self._payload["stack"] = enabled
        return self
    
    def wakeup(self, enabled: bool = True) -> "Notification":
        """Wake up matrix if off."""
        self._payload["wakeup"] = enabled
        return self
    
    def clients(self, client_list: List[str]) -> "Notification":
        """Forward to other AWTRIX devices."""
        self._payload["clients"] = client_list
        return self