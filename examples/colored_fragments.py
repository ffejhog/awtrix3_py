#!/usr/bin/env python3
"""Colored text fragments example."""

from awtrix3 import AwtrixClient, App

# Setup client
client = AwtrixClient(
    mqtt_host="localhost",
    mqtt_prefix="awtrix_ABCDEF"
)

def create_weather_display():
    """Create weather display with colored fragments."""
    fragments = [
        {"t": "Today: ", "c": "#FFFFFF"},
        {"t": "24°C", "c": "#FFA500"},
        {"t": " | ", "c": "#666666"},
        {"t": "Sunny", "c": "#FFFF00"}
    ]
    
    weather_app = (App()
                  .text_fragments(fragments)
                  .icon("sun")
                  .duration(10)
                  .scroll_speed(80))
    
    return weather_app.build()

def create_server_status():
    """Create server status with colored indicators."""
    fragments = [
        {"t": "Web: ", "c": "#FFFFFF"},
        {"t": "OK", "c": "#00FF00"},
        {"t": " DB: ", "c": "#FFFFFF"},
        {"t": "SLOW", "c": "#FFA500"},
        {"t": " API: ", "c": "#FFFFFF"},
        {"t": "DOWN", "c": "#FF0000"}
    ]
    
    status_app = (App()
                 .text_fragments(fragments)
                 .icon("server")
                 .duration(12))
    
    return status_app.build()

def create_stock_ticker():
    """Create stock ticker with colored price changes."""
    fragments = [
        {"t": "AAPL ", "c": "#FFFFFF"},
        {"t": "150.25", "c": "#00FF00"},
        {"t": " +2.1% ", "c": "#00FF00"},
        {"t": "TSLA ", "c": "#FFFFFF"},
        {"t": "245.80", "c": "#FF0000"},
        {"t": " -1.5%", "c": "#FF0000"}
    ]
    
    ticker_app = (App()
                 .text_fragments(fragments)
                 .icon("chart")
                 .duration(15)
                 .scroll_speed(60))
    
    return ticker_app.build()

def create_system_info():
    """Create system info with colored metrics."""
    fragments = [
        {"t": "CPU: ", "c": "#CCCCCC"},
        {"t": "45%", "c": "#00FF00"},
        {"t": " RAM: ", "c": "#CCCCCC"},
        {"t": "78%", "c": "#FFA500"},
        {"t": " DISK: ", "c": "#CCCCCC"},
        {"t": "92%", "c": "#FF4444"}
    ]
    
    system_app = (App()
                 .text_fragments(fragments)
                 .icon("monitor")
                 .duration(8))
    
    return system_app.build()

def demo_colored_fragments():
    """Demonstrate colored text fragments."""
    with client:
        print("Sending weather display...")
        client.custom_app("weather", **create_weather_display())
        
        print("Sending server status...")
        client.custom_app("servers", **create_server_status())
        
        print("Sending stock ticker...")
        client.custom_app("stocks", **create_stock_ticker())
        
        print("Sending system info...")
        client.custom_app("system", **create_system_info())
        
        print("All fragment examples sent!")

if __name__ == "__main__":
    demo_colored_fragments()