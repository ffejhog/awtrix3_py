# AWTRIX3 Python Client Library

A Python library for interacting with AWTRIX3 LED matrix displays via MQTT and HTTP APIs. Create custom apps, send notifications, control indicators, and more with a simple, fluent interface.

## Features

- 🚀 **Dual Transport**: MQTT (preferred) and HTTP support with automatic fallback
- 🎨 **Fluent API**: Chainable app builder for clean, readable code  
- 🔧 **Complete Coverage**: All AWTRIX3 endpoints supported
- 📊 **Rich Widgets**: Progress bars, charts, drawing commands, text effects
- 🎯 **Type Hints**: Full typing support for better IDE experience
- 🛡️ **Error Handling**: Comprehensive exception hierarchy
- 📱 **CLI Tool**: Command-line interface for quick operations

## Quick Start

### Installation

```bash
# Install with MQTT support
pip install awtrix3[mqtt]

# Install with HTTP support  
pip install awtrix3[http]

# Install with both transports
pip install awtrix3[all]
```

### Basic Usage

```python
from awtrix3 import AwtrixClient, App

# Initialize client
client = AwtrixClient(
    mqtt_host="localhost",
    mqtt_prefix="awtrix_ABCDEF",
    http_base="http://192.168.1.50"  # Fallback
)

# Create a custom app
app = (App()
       .text("Hello AWTRIX!")
       .icon("wifi")
       .rainbow(True)
       .duration(10))

# Send to device
with client:
    client.custom_app("hello", **app.build())
```

## API Overview

### AwtrixClient

The main client class supporting both MQTT and HTTP transports:

```python
# Custom apps
client.custom_app("name", **payload)
client.custom_apps_batch("base_name", [app1, app2])
client.delete_custom_app("name")

# Notifications  
client.notify(text="Alert!", icon="bell", sound="alarm")
client.dismiss_notification()

# Indicators
client.indicator(1, color_val="#FF0000", blink=500)

# Navigation
client.next_app()
client.previous_app() 
client.switch_app("Time")

# Power control
client.power(True)  # Turn on
client.sleep(3600)  # Sleep for 1 hour

# Sound
client.sound("alarm")
client.rtttl("Beep:d=4,o=5,b=100:e")

# Moodlight
client.moodlight(brightness=170, color_val="#FF00FF")

# Settings
client.settings(BRI=128, TEFF=3)

# Status (HTTP only)
stats = client.stats()
effects = client.effects()
```

### App Builder

Fluent interface for building custom app payloads:

```python
from awtrix3 import App

# Text and styling
app = (App()
       .text("Hello World")
       .text_color("#00FF00")
       .background("#000011")
       .icon("home")
       .duration(8))

# Effects
app = (App()
       .text("Rainbow!")
       .rainbow(True)
       .blink_text(500)
       .effect("matrix"))

# Charts and progress
app = (App()
       .text("Progress")
       .progress(75, "#00FF00", "#333333")
       .bar([10, 20, 30, 25, 35])
       .line([5, 15, 25, 20]))

# Drawing commands
app = (App()
       .draw_df(0, 0, 32, 8, "#001122")  # Background
       .draw_dt(2, 2, "HUD", "#FFFFFF")   # Text
       .draw_dc(16, 4, 3, "#FF0000"))     # Circle
```

### Colored Text Fragments

Display text with different colors per fragment:

```python
fragments = [
    {"t": "CPU: ", "c": "#FFFFFF"},
    {"t": "45%", "c": "#00FF00"},
    {"t": " RAM: ", "c": "#FFFFFF"}, 
    {"t": "78%", "c": "#FFA500"}
]

app = App().text_fragments(fragments).icon("monitor")
```

### Notifications

Enhanced notifications with additional features:

```python
from awtrix3 import Notification

notif = (Notification()
         .text("Washing done!")
         .icon("check")
         .sound("alarm")
         .hold(True)        # Hold until dismissed
         .wakeup(True)      # Wake up display
         .loop_sound(True)) # Loop sound
```

## Configuration

### Environment Variables

```bash
export AWTRIX_MQTT_HOST="localhost"
export AWTRIX_MQTT_PREFIX="awtrix_ABCDEF"
export AWTRIX_MQTT_USER="username"
export AWTRIX_MQTT_PASS="password" 
export AWTRIX_HTTP_BASE="http://192.168.1.50"
```

### Transport Selection

The client automatically selects the best available transport:

1. **MQTT preferred**: When `mqtt_host` and `mqtt_prefix` are configured
2. **HTTP fallback**: When only `http_base` is configured
3. **Manual override**: Use `transport="mqtt"` or `transport="http"` parameter

## Command Line Interface

The library includes a CLI tool for quick operations:

```bash
# Send custom app
awtrix3 custom myapp --text "Hello" --icon wifi --duration 10

# Send notification
awtrix3 notify --text "Alert!" --sound alarm --hold

# Control indicators
awtrix3 indicator 1 "#FF0000" --blink 500

# Power control
awtrix3 power on
awtrix3 power sleep 3600

# Get device stats
awtrix3 stats stats
```

## Examples

The `examples/` directory contains complete examples:

- `basic_custom.py` - Simple custom apps
- `washer_progress.py` - Washing machine progress tracker
- `soil_chart.py` - Garden soil moisture monitoring
- `drawing_hud.py` - Custom HUD with drawing commands  
- `colored_fragments.py` - Colored text examples

## Color Formats

Colors are accepted in multiple formats:

```python
# Hex strings
app.text_color("#FF0000")     # With hash
app.text_color("FF0000")      # Without hash

# RGB arrays/tuples  
app.text_color([255, 0, 0])
app.text_color((255, 0, 0))

# Special values
app.text_color("0")           # Black/off
```

## Error Handling

The library provides specific exceptions:

```python
from awtrix3.exceptions import (
    AwtrixError,           # Base exception
    TransportUnavailable,  # No transport configured
    MqttNotConnected,      # MQTT connection issues
    HttpRequestFailed,     # HTTP request failures
    PayloadValidationError # Invalid payloads
)

try:
    client.custom_app("test", text="Hello")
except MqttNotConnected:
    print("MQTT broker unavailable, trying HTTP...")
    client.custom_app("test", text="Hello", transport="http")
```

## Development

### Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=awtrix3

# Type checking
mypy awtrix3/

# Linting
ruff check awtrix3/
black --check awtrix3/
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality  
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Links

- [AWTRIX3 Documentation](https://blueforcer.github.io/awtrix3/)
- [AWTRIX3 GitHub](https://github.com/Blueforcer/awtrix3)
- [Issues & Support](https://github.com/awtrix3/awtrix3-python/issues)