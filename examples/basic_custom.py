#!/usr/bin/env python3
"""Basic custom app example for AWTRIX3."""

from awtrix3 import AwtrixClient, App

# Initialize client with MQTT (preferred) and HTTP fallback
client = AwtrixClient(
    mqtt_host="localhost",
    mqtt_user="homeassistant", 
    mqtt_pass="your_password",
    mqtt_prefix="awtrix_ABCDEF",
    http_base="http://192.168.1.50"
)

# Create a simple text app
simple_app = App().text("Hello AWTRIX!").duration(5)

# Create a more complex app with icon and effects
complex_app = (App()
               .text("Rainbow Text")
               .icon("wifi")
               .rainbow(True)
               .duration(10)
               .no_scroll(True))

# Send apps to device
with client:
    client.custom_app("hello", **simple_app.build())
    client.custom_app("rainbow", **complex_app.build())
    
    print("Apps sent successfully!")