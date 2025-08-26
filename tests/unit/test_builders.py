"""Tests for app builders."""

import pytest

from awtrix3.builders import App, Notification


class TestApp:
    """Test App builder."""
    
    def test_empty_app(self):
        app = App()
        assert app.build() == {}
    
    def test_basic_text_app(self):
        app = App().text("Hello World")
        payload = app.build()
        assert payload["text"] == "Hello World"
    
    def test_chained_methods(self):
        app = (App()
               .text("Test")
               .icon("wifi")
               .duration(10)
               .rainbow(True))
        
        payload = app.build()
        assert payload["text"] == "Test"
        assert payload["icon"] == "wifi"
        assert payload["duration"] == 10
        assert payload["rainbow"] is True
    
    def test_text_fragments(self):
        fragments = [
            {"t": "Hello", "c": "#FF0000"},
            {"t": "World", "c": "#00FF00"}
        ]
        app = App().text_fragments(fragments)
        payload = app.build()
        
        expected_fragments = [
            {"t": "Hello", "c": "FF0000"},
            {"t": "World", "c": "00FF00"}
        ]
        assert payload["text"] == expected_fragments
    
    def test_color_normalization(self):
        app = App().text_color("#FF0000").background([0, 255, 0])
        payload = app.build()
        
        assert payload["color"] == "#FF0000"
        assert payload["background"] == [0, 255, 0]
    
    def test_progress_bar(self):
        app = App().progress(75, "#00FF00", "#FF0000")
        payload = app.build()
        
        assert payload["progress"] == 75
        assert payload["progressC"] == "#00FF00"
        assert payload["progressBC"] == "#FF0000"
    
    def test_progress_clamping(self):
        app = App().progress(150)
        payload = app.build()
        assert payload["progress"] == 100
        
        app = App().progress(-10)
        payload = app.build()
        assert payload["progress"] == 0
    
    def test_bar_chart(self):
        app = App().bar([1, 2, 3, 4, 5])
        payload = app.build()
        
        assert payload["bar"] == [1, 2, 3, 4, 5]
        assert payload["autoscale"] is True
    
    def test_bar_chart_with_icon(self):
        app = App().icon("chart").bar([1, 2, 3, 4, 5])
        payload = app.build()
        
        # Should truncate to 11 values when icon is present
        assert len(payload["bar"]) <= 11
    
    def test_line_chart(self):
        app = App().line([10, 20, 30], color_val="#FF0000")
        payload = app.build()
        
        assert payload["line"] == [10, 20, 30]
        assert payload["color"] == "#FF0000"
    
    def test_drawing_commands(self):
        app = (App()
               .draw_dp(1, 1, "#FF0000")
               .draw_dl(0, 0, 10, 10, "#00FF00")
               .draw_dr(5, 5, 3, 3, "#0000FF")
               .draw_df(0, 0, 32, 8, "#FFFFFF"))
        
        payload = app.build()
        expected_draw = [
            {"dp": [1, 1, "#FF0000"]},
            {"dl": [0, 0, 10, 10, "#00FF00"]},
            {"dr": [5, 5, 3, 3, "#0000FF"]},
            {"df": [0, 0, 32, 8, "#FFFFFF"]}
        ]
        assert payload["draw"] == expected_draw
    
    def test_circle_drawing(self):
        app = App().draw_dc(16, 4, 3, "#FF0000").draw_dfc(20, 4, 2, "#00FF00")
        payload = app.build()
        
        expected_draw = [
            {"dc": [16, 4, 3, "#FF0000"]},
            {"dfc": [20, 4, 2, "#00FF00"]}
        ]
        assert payload["draw"] == expected_draw
    
    def test_text_drawing(self):
        app = App().draw_dt(0, 0, "Test", "#FFFFFF")
        payload = app.build()
        
        assert payload["draw"] == [{"dt": [0, 0, "Test", "#FFFFFF"]}]
    
    def test_bitmap_drawing(self):
        bitmap = [255, 0, 0] * 64  # Simple red bitmap
        app = App().draw_db(0, 0, 8, 8, bitmap)
        payload = app.build()
        
        assert payload["draw"] == [{"db": [0, 0, 8, 8, bitmap]}]
    
    def test_effects(self):
        app = (App()
               .effect("rain", {"speed": 50})
               .overlay("snow"))
        
        payload = app.build()
        assert payload["effect"] == "rain"
        assert payload["effectSettings"] == {"speed": 50}
        assert payload["overlay"] == "snow"
    
    def test_gradient_colors(self):
        app = App().gradient(["#FF0000", "#00FF00"])
        payload = app.build()
        
        assert payload["gradient"] == ["#FF0000", "#00FF00"]
    
    def test_lifetime_settings(self):
        app = App().lifetime(60, 1).save(True)
        payload = app.build()
        
        assert payload["lifetime"] == 60
        assert payload["lifetimeMode"] == 1
        assert payload["save"] is True
    
    def test_text_effects(self):
        app = App().blink_text(500).fade_text(1000)
        payload = app.build()
        
        assert payload["blinkText"] == 500
        assert payload["fadeText"] == 1000
    
    def test_icon_behavior(self):
        app = App().icon("wifi").push_icon(2)
        payload = app.build()
        
        assert payload["icon"] == "wifi"
        assert payload["pushIcon"] == 2


class TestNotification:
    """Test Notification builder (extends App)."""
    
    def test_notification_specific_methods(self):
        notif = (Notification()
                .text("Alert!")
                .hold(True)
                .sound("alarm")
                .loop_sound(True)
                .stack(False)
                .wakeup(True))
        
        payload = notif.build()
        assert payload["text"] == "Alert!"
        assert payload["hold"] is True
        assert payload["sound"] == "alarm"
        assert payload["loopSound"] is True
        assert payload["stack"] is False
        assert payload["wakeup"] is True
    
    def test_rtttl_sound(self):
        rtttl_string = "Alarm:d=4,o=5,b=180:c,d,e,f,g"
        notif = Notification().rtttl(rtttl_string)
        payload = notif.build()
        
        assert payload["rtttl"] == rtttl_string
    
    def test_client_forwarding(self):
        clients = ["awtrix_123", "192.168.1.100"]
        notif = Notification().clients(clients)
        payload = notif.build()
        
        assert payload["clients"] == clients
    
    def test_inheritance_from_app(self):
        # Notification should inherit all App methods
        notif = (Notification()
                .text("Test")
                .icon("alert")
                .rainbow(True)
                .duration(5)
                .hold(True))  # Notification-specific
        
        payload = notif.build()
        assert payload["text"] == "Test"
        assert payload["icon"] == "alert"
        assert payload["rainbow"] is True
        assert payload["duration"] == 5
        assert payload["hold"] is True