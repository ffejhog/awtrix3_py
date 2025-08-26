"""Command-line interface for AWTRIX3."""

import argparse
import json
import os
import sys
from typing import Any, Dict, Optional

from . import AwtrixClient, App, Notification, exceptions


def load_config() -> Dict[str, Any]:
    """Load configuration from environment variables."""
    return {
        "mqtt_host": os.getenv("AWTRIX_MQTT_HOST"),
        "mqtt_port": int(os.getenv("AWTRIX_MQTT_PORT", "1883")),
        "mqtt_user": os.getenv("AWTRIX_MQTT_USER"),
        "mqtt_pass": os.getenv("AWTRIX_MQTT_PASS"),
        "mqtt_prefix": os.getenv("AWTRIX_MQTT_PREFIX"),
        "http_base": os.getenv("AWTRIX_HTTP_BASE"),
        "http_timeout": float(os.getenv("AWTRIX_HTTP_TIMEOUT", "5.0")),
    }


def create_client(args) -> AwtrixClient:
    """Create AwtrixClient with config and CLI overrides."""
    config = load_config()
    
    # CLI overrides
    if hasattr(args, 'mqtt_host') and args.mqtt_host:
        config["mqtt_host"] = args.mqtt_host
    if hasattr(args, 'mqtt_prefix') and args.mqtt_prefix:
        config["mqtt_prefix"] = args.mqtt_prefix  
    if hasattr(args, 'http_base') and args.http_base:
        config["http_base"] = args.http_base
    if hasattr(args, 'transport') and args.transport:
        config["transport"] = args.transport
    
    return AwtrixClient(**{k: v for k, v in config.items() if v is not None})

def _build_payload(args, builder_cls) -> Dict[str, Any]:
    """Build notification or custom app payload from args."""
    if args.json_file:
        with open(args.json_file, 'r') as f:
            return json.load(f)
    elif args.text:
        instance = builder_cls().text(args.text)
        if args.icon:
            instance.icon(args.icon)
        if args.duration:
            instance.duration(args.duration)
        if args.color:
            instance.text_color(args.color)
        if hasattr(args, 'sound') and args.sound:
            instance.sound(args.sound)
        if hasattr(args, 'hold') and args.hold:
            instance.hold(True)
        return instance.build()
    else:
        raise ValueError("Must provide either --json-file or --text")



def cmd_custom(args) -> None:
    """Send custom app."""
    client = create_client(args)
    payload = _build_payload(args, App)
    
    with client:
        client.custom_app(args.name, transport=getattr(args, 'transport', None), **payload)
    print(f"Custom app '{args.name}' sent successfully")


def cmd_notify(args) -> None:
    """Send notification."""
    client = create_client(args)
    payload = _build_payload(args, Notification)
    
    with client:
        client.notify(transport=getattr(args, 'transport', None), **payload)
    print("Notification sent successfully")


def cmd_indicator(args) -> None:
    """Set indicator."""
    client = create_client(args)
    
    color_val = args.color if args.color != "0" else "0"
    
    with client:
        client.indicator(
            args.index, 
            color_val=color_val,
            blink=args.blink,
            fade=args.fade,
            transport=getattr(args, 'transport', None)
        )
    print(f"Indicator {args.index} set successfully")


def cmd_switch(args) -> None:
    """Switch apps."""
    client = create_client(args)
    
    with client:
        if args.action == "next":
            client.next_app(transport=getattr(args, 'transport', None))
        elif args.action == "previous":
            client.previous_app(transport=getattr(args, 'transport', None))
        elif args.action == "app":
            client.switch_app(args.name, transport=getattr(args, 'transport', None))
    print(f"App switching: {args.action} completed")


def cmd_power(args) -> None:
    """Control power."""
    client = create_client(args)
    
    with client:
        if args.action == "on":
            client.power(True, transport=getattr(args, 'transport', None))
        elif args.action == "off":
            client.power(False, transport=getattr(args, 'transport', None))
        elif args.action == "sleep":
            client.sleep(args.seconds, transport=getattr(args, 'transport', None))
    print(f"Power action: {args.action} completed")


def cmd_sound(args) -> None:
    """Play sound."""
    client = create_client(args)
    
    with client:
        if args.rtttl:
            client.rtttl(args.sound, transport=getattr(args, 'transport', None))
        else:
            client.sound(args.sound, transport=getattr(args, 'transport', None))
    print("Sound played successfully")


def cmd_moodlight(args) -> None:
    """Control moodlight."""
    client = create_client(args)
    
    with client:
        client.moodlight(
            brightness=args.brightness,
            color_val=args.color,
            kelvin=args.kelvin,
            transport=getattr(args, 'transport', None)
        )
    print("Moodlight updated successfully")


def cmd_stats(args) -> None:
    """Get device stats."""
    client = create_client(args)
    
    with client:
        if args.type == "stats":
            data = client.stats()
        elif args.type == "effects":
            data = client.effects()
        elif args.type == "transitions":
            data = client.transitions()
        elif args.type == "loop":
            data = client.loop()
    
    print(json.dumps(data, indent=2))


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="AWTRIX3 command-line client")
    parser.add_argument("--mqtt-host", help="MQTT broker host")
    parser.add_argument("--mqtt-prefix", help="MQTT topic prefix")
    parser.add_argument("--http-base", help="HTTP base URL")
    parser.add_argument("--transport", choices=["mqtt", "http"], help="Force transport")
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Custom app command
    custom_parser = subparsers.add_parser("custom", help="Send custom app")
    custom_parser.add_argument("name", help="App name")
    custom_parser.add_argument("--text", help="Text to display")
    custom_parser.add_argument("--icon", help="Icon ID")
    custom_parser.add_argument("--duration", type=int, help="Duration in seconds")
    custom_parser.add_argument("--color", help="Text color")
    custom_parser.add_argument("--json-file", help="Load payload from JSON file")
    custom_parser.set_defaults(func=cmd_custom)
    
    # Notification command  
    notify_parser = subparsers.add_parser("notify", help="Send notification")
    notify_parser.add_argument("--text", help="Text to display")
    notify_parser.add_argument("--icon", help="Icon ID")
    notify_parser.add_argument("--duration", type=int, help="Duration in seconds")
    notify_parser.add_argument("--color", help="Text color")
    notify_parser.add_argument("--sound", help="Sound to play")
    notify_parser.add_argument("--hold", action="store_true", help="Hold notification")
    notify_parser.add_argument("--json-file", help="Load payload from JSON file")
    notify_parser.set_defaults(func=cmd_notify)
    
    # Indicator command
    indicator_parser = subparsers.add_parser("indicator", help="Set indicator")
    indicator_parser.add_argument("index", type=int, choices=[1, 2, 3], help="Indicator index")
    indicator_parser.add_argument("color", help="Color (hex, RGB array, or '0' for off)")
    indicator_parser.add_argument("--blink", type=int, help="Blink interval (ms)")
    indicator_parser.add_argument("--fade", type=int, help="Fade interval (ms)")
    indicator_parser.set_defaults(func=cmd_indicator)
    
    # Switch command
    switch_parser = subparsers.add_parser("switch", help="Switch apps")
    switch_subparsers = switch_parser.add_subparsers(dest="action")
    switch_subparsers.add_parser("next", help="Next app")
    switch_subparsers.add_parser("previous", help="Previous app")
    app_parser = switch_subparsers.add_parser("app", help="Switch to specific app")
    app_parser.add_argument("name", help="App name")
    switch_parser.set_defaults(func=cmd_switch)
    
    # Power command
    power_parser = subparsers.add_parser("power", help="Control power")
    power_subparsers = power_parser.add_subparsers(dest="action")
    power_subparsers.add_parser("on", help="Turn on")
    power_subparsers.add_parser("off", help="Turn off")
    sleep_parser = power_subparsers.add_parser("sleep", help="Sleep mode")
    sleep_parser.add_argument("seconds", type=int, help="Sleep duration")
    power_parser.set_defaults(func=cmd_power)
    
    # Sound command
    sound_parser = subparsers.add_parser("sound", help="Play sound")
    sound_parser.add_argument("sound", help="Sound name/ID or RTTTL string")
    sound_parser.add_argument("--rtttl", action="store_true", help="Sound is RTTTL string")
    sound_parser.set_defaults(func=cmd_sound)
    
    # Moodlight command
    mood_parser = subparsers.add_parser("moodlight", help="Control moodlight")
    mood_parser.add_argument("--brightness", type=int, help="Brightness (0-255)")
    mood_parser.add_argument("--color", help="Color")
    mood_parser.add_argument("--kelvin", type=int, help="Color temperature")
    mood_parser.set_defaults(func=cmd_moodlight)
    
    # Stats command (HTTP only)
    stats_parser = subparsers.add_parser("stats", help="Get device info")
    stats_parser.add_argument("type", choices=["stats", "effects", "transitions", "loop"])
    stats_parser.set_defaults(func=cmd_stats)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        args.func(args)
    except exceptions.AwtrixError as e:
        print(f"AWTRIX Error: {e}", file=sys.stderr)
        sys.exit(1)
    except (ValueError, FileNotFoundError) as e:
        print(f"Input Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()