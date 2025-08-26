#!/usr/bin/env python3
"""Drawing commands HUD example."""

import time
from datetime import datetime
from awtrix3 import AwtrixClient, App

# Setup client
client = AwtrixClient(http_base="http://192.168.1.50")

def create_status_hud():
    """Create a custom HUD with drawing commands."""
    now = datetime.now()
    
    hud_app = (App()
               .no_scroll(True)
               .duration(10)
               # Background
               .draw_df(0, 0, 32, 8, "#001122")
               # Title bar
               .draw_df(0, 0, 32, 1, "#004488")
               # Status indicators
               .draw_dfc(2, 2, 1, "#00FF00")  # Green status
               .draw_dfc(6, 2, 1, "#FFA500")  # Orange status  
               .draw_dfc(10, 2, 1, "#FF0000") # Red status
               # Time display
               .draw_dt(16, 1, now.strftime("%H:%M"), "#FFFFFF")
               # Border
               .draw_dr(0, 0, 32, 8, "#666666"))
    
    return hud_app.build()

def create_progress_hud(progress_value):
    """Create HUD with progress bar."""
    bar_width = 24
    filled_width = int((progress_value / 100) * bar_width)
    
    hud_app = (App()
               .no_scroll(True)
               .duration(5)
               # Background
               .draw_df(0, 0, 32, 8, "#000000")
               # Progress bar background
               .draw_dr(4, 3, bar_width, 2, "#333333")
               # Progress bar fill
               .draw_df(4, 3, filled_width, 2, "#00AA00")
               # Progress text
               .draw_dt(1, 1, f"{progress_value}%", "#FFFFFF"))
    
    return hud_app.build()

def create_network_status():
    """Create network status visualization."""
    # Simulate signal strength (0-4 bars)
    signal_strength = 3
    
    hud_app = (App()
               .no_scroll(True)
               .duration(8)
               # Background
               .draw_df(0, 0, 32, 8, "#000011")
               # WiFi icon representation
               .draw_dt(2, 1, "WiFi", "#00FFFF")
               # Signal bars
               .draw_dr(20, 6, 2, 1, "#00FF00" if signal_strength >= 1 else "#333333")
               .draw_dr(23, 5, 2, 2, "#00FF00" if signal_strength >= 2 else "#333333")
               .draw_dr(26, 4, 2, 3, "#00FF00" if signal_strength >= 3 else "#333333")
               .draw_dr(29, 3, 2, 4, "#00FF00" if signal_strength >= 4 else "#333333"))
    
    return hud_app.build()

def demo_drawing_commands():
    """Demonstrate various drawing commands."""
    with client:
        # Show status HUD
        print("Sending status HUD...")
        client.custom_app("hud", **create_status_hud())
        time.sleep(12)
        
        # Show progress HUD with animation
        print("Sending progress animation...")
        for progress in range(0, 101, 10):
            client.custom_app("progress", **create_progress_hud(progress))
            time.sleep(1)
        
        time.sleep(3)
        
        # Show network status
        print("Sending network status...")
        client.custom_app("network", **create_network_status())
        time.sleep(10)
        
        # Clean up
        client.delete_custom_app("hud")
        client.delete_custom_app("progress") 
        client.delete_custom_app("network")
        
        print("Demo complete!")

if __name__ == "__main__":
    demo_drawing_commands()