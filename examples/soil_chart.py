#!/usr/bin/env python3
"""Garden soil moisture chart example."""

import random
import time
from datetime import datetime
from awtrix3 import AwtrixClient, App

# Setup client
client = AwtrixClient(
    mqtt_host="192.168.1.100",
    mqtt_prefix="awtrix_garden"
)

def get_soil_moisture_readings():
    """Simulate soil moisture sensor readings (0-100%)."""
    # Simulate 11 sensor readings (max for chart with icon)
    return [random.randint(20, 80) for _ in range(11)]

def create_soil_chart():
    """Create soil moisture chart app."""
    readings = get_soil_moisture_readings()
    avg_moisture = sum(readings) // len(readings)
    
    # Color based on average moisture
    if avg_moisture > 60:
        color = "#00FF00"  # Green - good
    elif avg_moisture > 30:
        color = "#FFA500"  # Orange - ok
    else:
        color = "#FF0000"  # Red - dry
    
    # Create chart app
    soil_app = (App()
               .text(f"Soil {avg_moisture}%")
               .icon("plant")
               .line(readings, color_val=color)
               .autoscale(True)
               .duration(15))
    
    return soil_app.build()

def create_watering_notification(low_sensors):
    """Create notification for low moisture sensors."""
    from awtrix3 import Notification
    
    return (Notification()
           .text(f"Water needed! {low_sensors} sensors low")
           .icon("droplet")
           .color("#FF4444")
           .sound("water_drop")
           .duration(8)
           .wakeup(True)
           .build())

def monitor_garden():
    """Monitor garden soil moisture continuously."""
    with client:
        while True:
            try:
                # Update soil chart
                chart_payload = create_soil_chart()
                client.custom_app("soil", **chart_payload)
                
                # Check for low moisture and send notification if needed
                readings = get_soil_moisture_readings()
                low_sensors = sum(1 for reading in readings if reading < 25)
                
                if low_sensors > 0:
                    notification = create_watering_notification(low_sensors)
                    client.notify(**notification)
                
                # Update every 5 minutes
                time.sleep(5 * 60)
                
            except KeyboardInterrupt:
                print("Stopping garden monitor...")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(30)  # Wait 30s before retry

if __name__ == "__main__":
    monitor_garden()