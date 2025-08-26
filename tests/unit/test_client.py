"""Tests for AwtrixClient."""

import json
from unittest.mock import Mock, patch

import pytest

from awtrix3 import AwtrixClient
from awtrix3.exceptions import HttpRequestFailed, MqttNotConnected, TransportUnavailable


class TestTransportSelection:
    """Test transport selection logic."""
    
    def test_mqtt_preferred_when_both_available(self):
        client = AwtrixClient(
            mqtt_host="localhost",
            mqtt_prefix="awtrix_test",
            http_base="http://192.168.1.50"
        )
        assert client._get_transport() == "mqtt"
    
    def test_http_fallback_when_mqtt_incomplete(self):
        client = AwtrixClient(
            mqtt_host="localhost",  # Missing prefix
            http_base="http://192.168.1.50"
        )
        assert client._get_transport() == "http"
    
    def test_explicit_transport_override(self):
        client = AwtrixClient(http_base="http://192.168.1.50")
        assert client._get_transport("http") == "http"
    
    def test_no_transport_configured(self):
        client = AwtrixClient()
        with pytest.raises(TransportUnavailable):
            client._get_transport()
    
    def test_mqtt_requested_but_not_configured(self):
        client = AwtrixClient(http_base="http://192.168.1.50")
        with pytest.raises(TransportUnavailable):
            client._get_transport("mqtt")
    
    def test_http_requested_but_not_configured(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        with pytest.raises(TransportUnavailable):
            client._get_transport("http")


class TestMqttTransport:
    """Test MQTT transport functionality."""
    
    @patch('awtrix3.client.mqtt')
    def test_mqtt_connection(self, mock_mqtt_module):
        mock_client = Mock()
        mock_mqtt_module.Client.return_value = mock_client
        
        client = AwtrixClient(
            mqtt_host="localhost",
            mqtt_prefix="awtrix_test",
            mqtt_user="user",
            mqtt_pass="pass"
        )
        
        # Simulate successful connection
        def mock_connect(host, port, keepalive):
            # Trigger on_connect callback
            client._mqtt_client.on_connect(None, None, None, 0)
        
        mock_client.connect.side_effect = mock_connect
        
        client._connect_mqtt()
        
        mock_client.username_pw_set.assert_called_once_with("user", "pass")
        mock_client.connect.assert_called_once_with("localhost", 1883, 60)
        mock_client.loop_start.assert_called_once()
        assert client._mqtt_connected
    
    @patch('awtrix3.client.mqtt')
    def test_mqtt_publish(self, mock_mqtt_module):
        mock_client = Mock()
        mock_mqtt_module.Client.return_value = mock_client
        
        # Mock successful publish
        mock_result = Mock()
        mock_result.rc = 0
        mock_client.publish.return_value = mock_result
        
        client = AwtrixClient(
            mqtt_host="localhost",
            mqtt_prefix="awtrix_test"
        )
        client._mqtt_connected = True
        client._mqtt_client = mock_client
        
        payload = {"text": "Hello"}
        client._mqtt_publish("custom/test", payload)
        
        expected_topic = "awtrix_test/custom/test"
        expected_payload = '{"text":"Hello"}'
        mock_client.publish.assert_called_once_with(expected_topic, expected_payload)
    
    @patch('awtrix3.client.mqtt')
    def test_mqtt_publish_empty_payload_deletes(self, mock_mqtt_module):
        mock_client = Mock()
        mock_mqtt_module.Client.return_value = mock_client
        
        mock_result = Mock()
        mock_result.rc = 0
        mock_client.publish.return_value = mock_result
        
        client = AwtrixClient(
            mqtt_host="localhost",
            mqtt_prefix="awtrix_test"
        )
        client._mqtt_connected = True
        client._mqtt_client = mock_client
        
        client._mqtt_publish("custom/test", {})
        
        expected_topic = "awtrix_test/custom/test"
        mock_client.publish.assert_called_once_with(expected_topic, "")
    
    def test_mqtt_not_connected_error(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        client._mqtt_connected = False
        
        with pytest.raises(MqttNotConnected):
            client._mqtt_publish("test", {})


class TestHttpTransport:
    """Test HTTP transport functionality."""
    
    @patch('awtrix3.client.requests')
    def test_http_get_request(self, mock_requests):
        mock_response = Mock()
        mock_response.json.return_value = {"status": "ok"}
        mock_requests.get.return_value = mock_response
        
        client = AwtrixClient(http_base="http://192.168.1.50")
        client._requests = mock_requests
        
        result = client._http_request("GET", "stats")
        
        mock_requests.get.assert_called_once()
        assert result == {"status": "ok"}
    
    @patch('awtrix3.client.requests')
    def test_http_post_request(self, mock_requests):
        mock_response = Mock()
        mock_response.content = b""
        mock_requests.post.return_value = mock_response
        
        client = AwtrixClient(http_base="http://192.168.1.50")
        client._requests = mock_requests
        
        payload = {"text": "Hello"}
        client._http_request("POST", "custom", payload, {"name": "test"})
        
        expected_url = "http://192.168.1.50/api/custom"
        mock_requests.post.assert_called_once()
        args, kwargs = mock_requests.post.call_args
        assert args[0] == expected_url
        assert kwargs["json"] == payload
        assert kwargs["params"] == {"name": "test"}
    
    @patch('awtrix3.client.requests')
    def test_http_error_handling(self, mock_requests):
        from requests.exceptions import HTTPError
        
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_response.raise_for_status.side_effect = HTTPError(response=mock_response)
        mock_requests.get.return_value = mock_response
        
        client = AwtrixClient(http_base="http://192.168.1.50")
        client._requests = mock_requests
        
        with pytest.raises(HttpRequestFailed) as exc_info:
            client._http_request("GET", "invalid")
        
        assert exc_info.value.status_code == 404
        assert "Not Found" in str(exc_info.value)


class TestClientMethods:
    """Test high-level client methods."""
    
    def test_custom_app_mqtt(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            payload = {"text": "Hello", "duration": 10}
            client.custom_app("myapp", **payload)
            
            mock_publish.assert_called_once_with("custom/myapp", payload)
    
    def test_custom_app_http(self):
        client = AwtrixClient(http_base="http://192.168.1.50")
        
        with patch.object(client, '_http_request') as mock_request:
            payload = {"text": "Hello", "duration": 10}
            client.custom_app("myapp", **payload)
            
            mock_request.assert_called_once_with(
                "POST", "custom", payload, {"name": "myapp"}
            )
    
    def test_notification_with_transport_override(self):
        client = AwtrixClient(
            mqtt_host="localhost",
            mqtt_prefix="test",
            http_base="http://192.168.1.50"
        )
        
        with patch.object(client, '_http_request') as mock_request:
            payload = {"text": "Alert!", "hold": True}
            client.notify(transport="http", **payload)
            
            mock_request.assert_called_once_with("POST", "notify", payload)
    
    def test_indicator_with_color_normalization(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.indicator(1, color_val="#FF0000", blink=500)
            
            expected_payload = {"color": "#FF0000", "blink": 500}
            mock_publish.assert_called_once_with("indicator1", expected_payload)
    
    def test_indicator_off(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.indicator(2, color_val="0")
            
            expected_payload = {"color": "0"}
            mock_publish.assert_called_once_with("indicator2", expected_payload)
    
    def test_indicator_invalid_index(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with pytest.raises(ValueError):
            client.indicator(4, color_val="#FF0000")
    
    def test_power_control(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.power(True)
            mock_publish.assert_called_with("power", {"power": True})
            
            client.power(False)
            mock_publish.assert_called_with("power", {"power": False})
    
    def test_sleep_mode(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.sleep(3600)
            
            expected_payload = {"sleep": 3600}
            mock_publish.assert_called_once_with("sleep", expected_payload)
    
    def test_moodlight_with_all_options(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.moodlight(brightness=170, color_val="#FF00FF", kelvin=2300)
            
            expected_payload = {
                "brightness": 170,
                "color": "#FF00FF",
                "kelvin": 2300
            }
            mock_publish.assert_called_once_with("moodlight", expected_payload)
    
    def test_moodlight_disable(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.moodlight()
            
            mock_publish.assert_called_once_with("moodlight", {})
    
    def test_app_navigation(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, '_mqtt_publish') as mock_publish:
            client.next_app()
            mock_publish.assert_called_with("nextapp", {})
            
            client.previous_app()
            mock_publish.assert_called_with("previousapp", {})
            
            client.switch_app("Time")
            mock_publish.assert_called_with("switch", {"name": "Time"})
    
    def test_context_manager(self):
        client = AwtrixClient(mqtt_host="localhost", mqtt_prefix="test")
        
        with patch.object(client, 'disconnect') as mock_disconnect:
            with client:
                pass
            mock_disconnect.assert_called_once()