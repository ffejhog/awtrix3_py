#!/usr/bin/env python3
"""Washing machine progress indicator example."""

import time
from awtrix3 import AwtrixClient, App

# Setup client
client = AwtrixClient(
    mqtt_host="localhost",
    mqtt_prefix="awtrix_ABCDEF"
)

def simulate_wash_cycle():
    """Simulate a 30-minute wash cycle."""
    cycle_duration = 30 * 60  # 30 minutes in seconds
    
    with client:
        for elapsed in range(0, cycle_duration + 1, 60):  # Update every minute
            progress = int((elapsed / cycle_duration) * 100)
            remaining_minutes = (cycle_duration - elapsed) // 60
            
            # Create progress app
            washer_app = (App()
                         .text(f"Wash {remaining_minutes}m")
                         .icon("washing_machine")
                         .progress(progress, "#00FF00", "#333333")
                         .duration(8))
            
            client.custom_app("washer", **washer_app.build())
            
            if elapsed < cycle_duration:
                time.sleep(60)  # Wait 1 minute
        
        # Send completion notification
        client.notify(
            text="Washing done!",
            icon="check",
            sound="alarm",
            color="#00FF00",
            duration=10,
            wakeup=True
        )
        
        # Remove washer app
        client.delete_custom_app("washer")

if __name__ == "__main__":
    simulate_wash_cycle()