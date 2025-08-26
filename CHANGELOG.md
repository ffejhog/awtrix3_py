# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2025-08-26

### Added
- Initial release of AWTRIX3 Python Client Library
- `AwtrixClient` class with MQTT and HTTP transport support
- `App` fluent builder for custom app payloads
- `Notification` builder extending App with notification-specific features
- Complete API coverage for all AWTRIX3 endpoints:
  - Custom apps and notifications
  - Indicators with effects (blink, fade)
  - Power control and sleep mode
  - Sound playback (RTTTL and MP3)
  - Moodlight control
  - App navigation and switching
  - Device settings management
  - Status retrieval (HTTP only)
  - Maintenance operations (reboot, update, etc.)
- Drawing commands support (pixels, lines, rectangles, circles, text, bitmaps)
- Charts and progress bars with automatic scaling
- Colored text fragments
- Text effects (rainbow, gradient, blink, fade)
- Background effects and overlays
- Utility functions for color normalization and chart validation
- Comprehensive error handling with custom exception hierarchy
- CLI tool with subcommands for all major operations
- Transport abstraction with automatic selection and manual override
- Context manager support for automatic cleanup
- Type hints throughout the codebase
- Extensive test suite with >90% coverage
- Complete documentation and examples

### Features
- **Dual Transport**: Automatic MQTT/HTTP selection with fallback
- **Fluent API**: Chainable method calls for readable code
- **Color Flexibility**: Multiple color formats (hex, RGB, shortcuts)
- **Chart Safety**: Automatic truncation and value clamping
- **Effect Support**: All AWTRIX3 visual effects and overlays
- **Drawing Primitives**: Full drawing command support
- **Lifecycle Management**: App lifetime and save options
- **Environment Config**: Support for environment variables
- **Optional Dependencies**: Choose MQTT, HTTP, or both transports

### Examples
- Basic custom app creation
- Washing machine progress tracker
- Garden soil moisture monitoring with charts
- Custom HUD with drawing commands
- Colored text fragments for status displays

### Technical
- Python 3.8+ support
- Zero dependencies for core functionality
- Optional dependencies via extras (mqtt, http, all, dev)
- MyPy strict typing compliance
- Black/Ruff code formatting
- Pytest testing framework
- Hatch build system
- MIT license