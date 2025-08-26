"""AWTRIX3 client with MQTT and HTTP transport support."""

import json
import logging
import threading
from typing import Any, Dict, List, Optional, Union

from .exceptions import HttpRequestFailed, MqttNotConnected, TransportUnavailable
from .utils import ColorType, color, compact_json

logger = logging.getLogger(__name__)


class AwtrixClient:
    """AWTRIX3 client supporting both MQTT and HTTP transports."""
    
    def __init__(
        self,
        mqtt_host: Optional[str] = None,
        mqtt_port: int = 1883,
        mqtt_user: Optional[str] = None,
        mqtt_pass: Optional[str] = None,
        mqtt_prefix: Optional[str] = None,
        http_base: Optional[str] = None,
        http_timeout: float = 5.0,
    ) -> None:
        """
        Initialize AWTRIX client.
        
        Args:
            mqtt_host: MQTT broker hostname
            mqtt_port: MQTT broker port
            mqtt_user: MQTT username
            mqtt_pass: MQTT password  
            mqtt_prefix: MQTT topic prefix (e.g., "awtrix_ABCDEF")
            http_base: HTTP base URL (e.g., "http://192.168.1.50")
            http_timeout: HTTP request timeout in seconds
        """
        # MQTT config
        self.mqtt_host = mqtt_host
        self.mqtt_port = mqtt_port
        self.mqtt_user = mqtt_user
        self.mqtt_pass = mqtt_pass
        self.mqtt_prefix = mqtt_prefix
        self._mqtt_client = None
        self._mqtt_connected = False
        self._mqtt_connect_event = threading.Event()
        self._mqtt_connect_error: Optional[str] = None
        
        # HTTP config
        self.http_base = http_base.rstrip('/') if http_base else None
        self.http_timeout = http_timeout
        self._requests = None
        
        logger.debug(f"Initialized client - MQTT: {bool(mqtt_host)}, HTTP: {bool(http_base)}")
    
    def _get_transport(self, transport: Optional[str] = None) -> str:
        """Determine which transport to use."""
        if transport:
            if transport == "mqtt" and not self.mqtt_host:
                raise TransportUnavailable("MQTT transport requested but not configured")
            if transport == "http" and not self.http_base:
                raise TransportUnavailable("HTTP transport requested but not configured")
            return transport
            
        # Auto-select transport
        if self.mqtt_host and self.mqtt_prefix:
            return "mqtt"
        elif self.http_base:
            return "http"
        else:
            raise TransportUnavailable("No transport configured")
    
    def _ensure_mqtt_connected(self) -> None:
        """Ensure MQTT client is connected."""
        if not self._mqtt_connected:
            self._connect_mqtt()
    
    def _connect_mqtt(self) -> None:
        """Connect to MQTT broker."""
        try:
            import paho.mqtt.client as mqtt
        except ImportError:
            raise TransportUnavailable(
                "MQTT transport requires paho-mqtt. Install with: pip install awtrix3[mqtt]"
            )

        if not self.mqtt_host:
            raise TransportUnavailable("MQTT host not configured")

        self._mqtt_client = mqtt.Client()
        self._mqtt_connect_event.clear()
        self._mqtt_connect_error = None
        
        if self.mqtt_user and self.mqtt_pass:
            self._mqtt_client.username_pw_set(self.mqtt_user, self.mqtt_pass)

        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                self._mqtt_connected = True
                logger.debug("MQTT connected")
            else:
                self._mqtt_connect_error = f"MQTT connection failed with code {rc}"
                logger.error(f"MQTT connection failed with code: {rc}")
            self._mqtt_connect_event.set()

        def on_disconnect(client, userdata, rc):
            self._mqtt_connected = False
            logger.debug("MQTT disconnected")

        self._mqtt_client.on_connect = on_connect
        self._mqtt_client.on_disconnect = on_disconnect

        try:
            self._mqtt_client.connect(self.mqtt_host, self.mqtt_port, 60)
            self._mqtt_client.loop_start()

            logger.debug("Waiting for MQTT connection...")
            if not self._mqtt_connect_event.wait(timeout=10):
                self._mqtt_client.loop_stop()
                raise MqttNotConnected("MQTT connection timed out")

            if self._mqtt_connect_error:
                self._mqtt_client.loop_stop()
                raise MqttNotConnected(self._mqtt_connect_error)

        except Exception as e:
            if self._mqtt_client:
                self._mqtt_client.loop_stop()
            raise MqttNotConnected(f"Failed to connect to MQTT broker: {e}")
    
    def _ensure_requests(self):
        """Ensure requests library is available."""
        if self._requests is None:
            try:
                import requests
                self._requests = requests
            except ImportError:
                raise TransportUnavailable(
                    "HTTP transport requires requests. Install with: pip install awtrix3[http]"
                )
        return self._requests
    
    def _mqtt_publish(self, topic: str, payload: Union[str, Dict[str, Any]]) -> None:
        """Publish to MQTT topic."""
        self._ensure_mqtt_connected()
        
        if not self._mqtt_connected:
            raise MqttNotConnected("MQTT client not connected")
        
        full_topic = f"{self.mqtt_prefix}/{topic}"
        
        if isinstance(payload, dict):
            if not payload:  # Empty dict deletes the app
                payload_str = ""
            else:
                payload_str = compact_json(payload)
        else:
            payload_str = str(payload)
        
        logger.debug(f"MQTT publish: {full_topic} = {payload_str}")
        result = self._mqtt_client.publish(full_topic, payload_str)
        
        if result.rc != 0:
            raise MqttNotConnected(f"MQTT publish failed: {result.rc}")
    
    def _http_request(self, method: str, endpoint: str, 
                     payload: Optional[Dict[str, Any]] = None,
                     params: Optional[Dict[str, Any]] = None) -> Any:
        """Make HTTP request."""
        requests = self._ensure_requests()
        
        if not self.http_base:
            raise TransportUnavailable("HTTP base URL not configured")
        
        url = f"{self.http_base}/api/{endpoint}"
        
        kwargs = {
            "timeout": self.http_timeout,
            "params": params or {}
        }
        
        if payload is not None:
            kwargs["json"] = payload
        
        logger.debug(f"HTTP {method}: {url} params={params} payload={payload}")
        
        try:
            response = getattr(requests, method.lower())(url, **kwargs)
            response.raise_for_status()
            
            if response.content:
                return response.json()
            return None
            
        except requests.exceptions.RequestException as e:
            if hasattr(e, 'response') and e.response is not None:
                raise HttpRequestFailed(e.response.status_code, e.response.text)
            raise HttpRequestFailed(0, str(e))
    
    # Custom Apps
    def custom_app(self, name: str, transport: Optional[str] = None, **payload) -> None:
        """Send custom app to device."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            topic = f"custom/{name}"
            self._mqtt_publish(topic, payload)
        else:
            self._http_request("POST", "custom", payload, {"name": name})
    
    def custom_apps_batch(self, base_name: str, apps: List[Dict[str, Any]], 
                         transport: Optional[str] = None) -> None:
        """Send multiple custom apps as a batch."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            topic = f"custom/{base_name}"
            self._mqtt_publish(topic, apps)
        else:
            self._http_request("POST", "custom", apps, {"name": base_name})
    
    def delete_custom_app(self, name: str, transport: Optional[str] = None) -> None:
        """Delete custom app by sending empty payload."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            topic = f"custom/{name}"
            self._mqtt_publish(topic, {})
        else:
            self._http_request("POST", "custom", {}, {"name": name})
    
    # Notifications
    def notify(self, transport: Optional[str] = None, **payload) -> None:
        """Send notification."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("notify", payload)
        else:
            self._http_request("POST", "notify", payload)
    
    def dismiss_notification(self, transport: Optional[str] = None) -> None:
        """Dismiss current notification."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("notify/dismiss", {})
        else:
            self._http_request("POST", "notify/dismiss", {})
    
    # Indicators
    def indicator(self, idx: int, color_val: Optional[ColorType] = None,
                 blink: Optional[int] = None, fade: Optional[int] = None,
                 transport: Optional[str] = None) -> None:
        """Set colored indicator (1-3)."""
        if idx not in [1, 2, 3]:
            raise ValueError("Indicator index must be 1, 2, or 3")
        
        payload = {}
        if color_val is not None:
            payload["color"] = color(color_val)
        if blink is not None:
            payload["blink"] = blink
        if fade is not None:
            payload["fade"] = fade
        
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish(f"indicator{idx}", payload)
        else:
            self._http_request("POST", f"indicator{idx}", payload)
    
    # Navigation
    def next_app(self, transport: Optional[str] = None) -> None:
        """Switch to next app."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("nextapp", {})
        else:
            self._http_request("POST", "nextapp", {})
    
    def previous_app(self, transport: Optional[str] = None) -> None:
        """Switch to previous app."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("previousapp", {})
        else:
            self._http_request("POST", "previousapp", {})
    
    def switch_app(self, name: str, transport: Optional[str] = None) -> None:
        """Switch to specific app."""
        payload = {"name": name}
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("switch", payload)
        else:
            self._http_request("POST", "switch", payload)
    
    # Power/Sleep
    def power(self, on: bool, transport: Optional[str] = None) -> None:
        """Turn matrix on/off."""
        payload = {"power": on}
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("power", payload)
        else:
            self._http_request("POST", "power", payload)
    
    def sleep(self, seconds: int, transport: Optional[str] = None) -> None:
        """Put device in deep sleep."""
        payload = {"sleep": seconds}
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("sleep", payload)
        else:
            self._http_request("POST", "sleep", payload)
    
    # Sound
    def sound(self, name_or_id: str, transport: Optional[str] = None) -> None:
        """Play sound from MELODIES folder or MP3 number."""
        payload = {"sound": name_or_id}
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("sound", payload)
        else:
            self._http_request("POST", "sound", payload)
    
    def rtttl(self, rtttl_str: str, transport: Optional[str] = None) -> None:
        """Play RTTTL sound string."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("rtttl", rtttl_str)
        else:
            # Note: HTTP API expects raw string, not JSON
            self._http_request("POST", "rtttl", {"rtttl": rtttl_str})
    
    # Moodlight
    def moodlight(self, brightness: Optional[int] = None, 
                 color_val: Optional[ColorType] = None,
                 kelvin: Optional[int] = None,
                 transport: Optional[str] = None) -> None:
        """Set moodlight. Send empty payload to disable."""
        payload = {}
        
        if brightness is not None:
            payload["brightness"] = brightness
        if color_val is not None:
            payload["color"] = color(color_val)
        if kelvin is not None:
            payload["kelvin"] = kelvin
        
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("moodlight", payload)
        else:
            self._http_request("POST", "moodlight", payload)
    
    # Settings
    def settings(self, transport: Optional[str] = None, **settings) -> None:
        """Update device settings."""
        selected_transport = self._get_transport(transport)
        
        if selected_transport == "mqtt":
            self._mqtt_publish("settings", settings)
        else:
            self._http_request("POST", "settings", settings)
    
    # Status (HTTP only)
    def stats(self) -> Dict[str, Any]:
        """Get device statistics."""
        return self._http_request("GET", "stats")
    
    def effects(self) -> List[str]:
        """Get list of available effects."""
        return self._http_request("GET", "effects")
    
    def transitions(self) -> List[str]:
        """Get list of available transitions."""
        return self._http_request("GET", "transitions")
    
    def loop(self) -> List[str]:
        """Get list of apps in loop."""
        return self._http_request("GET", "loop")
    
    # Maintenance (HTTP only)
    def reboot(self) -> None:
        """Reboot device."""
        self._http_request("POST", "reboot")
    
    def doupdate(self) -> None:
        """Trigger firmware update."""
        self._http_request("POST", "doupdate")
    
    def erase(self) -> None:
        """Factory reset (WARNING: destructive!)."""
        self._http_request("POST", "erase")
    
    def reset_settings(self) -> None:
        """Reset all settings."""
        self._http_request("POST", "resetSettings")
    
    def disconnect(self) -> None:
        """Disconnect from MQTT broker."""
        if self._mqtt_client and self._mqtt_connected:
            self._mqtt_client.loop_stop()
            self._mqtt_client.disconnect()
            self._mqtt_connected = False
            logger.debug("MQTT disconnected")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()