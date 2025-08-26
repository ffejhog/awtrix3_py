"""Utility functions for AWTRIX3 library."""

import json
from typing import Any, List, Tuple, Union, Dict

ColorType = Union[str, List[int], Tuple[int, int, int]]


def color(value: ColorType) -> Union[str, List[int]]:
    """
    Normalize color input to a consistent format.
    
    Args:
        value: Color as hex string ("#RRGGBB" or "RRGGBB"), RGB tuple/list, or "0" for black
        
    Returns:
        Normalized color as hex string or RGB list
        
    Examples:
        >>> color("#FF0000")
        "#FF0000"
        >>> color("FF0000")
        "#FF0000"
        >>> color([255, 0, 0])
        [255, 0, 0]
        >>> color((255, 0, 0))
        [255, 0, 0]
        >>> color("0")
        "0"
    """
    if value == "0":
        return "0"
        
    if isinstance(value, str):
        # Handle hex strings
        if value.startswith("#"):
            return value.upper()
        else:
            return f"#{value.upper()}"
            
    elif isinstance(value, (list, tuple)):
        # Handle RGB arrays/tuples - clamp values to 0-255
        return [max(0, min(255, int(c))) for c in value[:3]]
        
    raise ValueError(f"Invalid color format: {value}")


def fragments(text_fragments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Convert text fragments to AWTRIX format.
    
    Args:
        text_fragments: List of {"t": text, "c": color} dicts
        
    Returns:
        Properly formatted fragments for AWTRIX
        
    Examples:
        >>> fragments([{"t": "Hello", "c": "#FF0000"}, {"t": "World", "c": "#00FF00"}])
        [{"t": "Hello", "c": "FF0000"}, {"t": "World", "c": "00FF00"}]
    """
    result = []
    for fragment in text_fragments:
        new_fragment = fragment.copy()
        if "c" in new_fragment:
            color_val = new_fragment["c"]
            if isinstance(color_val, str) and color_val.startswith("#"):
                new_fragment["c"] = color_val[1:]  # Remove # for fragments
            elif isinstance(color_val, (list, tuple)):
                # Convert RGB to hex for fragments
                r, g, b = color_val[:3]
                new_fragment["c"] = f"{r:02X}{g:02X}{b:02X}"
        result.append(new_fragment)
    return result


def safe_chart(values: List[Union[int, float]], max_length: int = 16, with_icon: bool = False) -> List[int]:
    """
    Ensure chart data is within AWTRIX limits.
    
    Args:
        values: Chart data values
        max_length: Maximum number of values (16 without icon, 11 with icon)
        with_icon: Whether chart will be displayed with an icon
        
    Returns:
        Truncated and clamped chart data
        
    Examples:
        >>> safe_chart([1, 2, 3, 4, 5])
        [1, 2, 3, 4, 5]
        >>> safe_chart(list(range(20)), with_icon=True)
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    """
    limit = 11 if with_icon else max_length
    
    # Truncate to limit
    truncated = values[:limit]
    
    # Clamp values to reasonable range (0-255 for display)
    clamped = [max(0, min(255, int(v))) for v in truncated]
    
    return clamped


def build_pages(*apps: Any) -> List[Dict[str, Any]]:
    """
    Build multiple pages from App instances.
    
    Args:
        *apps: App instances to convert to pages
        
    Returns:
        List of app payloads ready for batch sending
    """
    pages = []
    for app in apps:
        if hasattr(app, 'build'):
            pages.append(app.build())
        elif isinstance(app, dict):
            pages.append(app)
        else:
            raise ValueError(f"Invalid app type: {type(app)}")
    return pages


def compact_json(obj: Any) -> str:
    """
    Generate compact JSON string for MQTT payloads.
    
    Args:
        obj: Object to serialize
        
    Returns:
        Compact JSON string
    """
    return json.dumps(obj, separators=(',', ':'), ensure_ascii=False)