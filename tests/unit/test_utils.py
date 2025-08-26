"""Tests for utility functions."""

import pytest

from awtrix3.utils import color, fragments, safe_chart, build_pages


class TestColor:
    """Test color normalization function."""
    
    def test_hex_with_hash(self):
        assert color("#FF0000") == "#FF0000"
        assert color("#ff0000") == "#FF0000"
    
    def test_hex_without_hash(self):
        assert color("FF0000") == "#FF0000"
        assert color("ff0000") == "#FF0000"
    
    def test_rgb_list(self):
        assert color([255, 0, 0]) == [255, 0, 0]
        assert color([300, -10, 128]) == [255, 0, 128]  # Clamped
    
    def test_rgb_tuple(self):
        assert color((255, 0, 0)) == [255, 0, 0]
        assert color((300, -10, 128)) == [255, 0, 128]  # Clamped
    
    def test_black_shorthand(self):
        assert color("0") == "0"
    
    def test_invalid_format(self):
        with pytest.raises(ValueError):
            color(123)


class TestFragments:
    """Test text fragments conversion."""
    
    def test_basic_fragments(self):
        input_frags = [
            {"t": "Hello", "c": "#FF0000"},
            {"t": "World", "c": "#00FF00"}
        ]
        expected = [
            {"t": "Hello", "c": "FF0000"},
            {"t": "World", "c": "00FF00"}
        ]
        assert fragments(input_frags) == expected
    
    def test_rgb_color_fragments(self):
        input_frags = [
            {"t": "Test", "c": [255, 0, 0]}
        ]
        expected = [
            {"t": "Test", "c": "FF0000"}
        ]
        assert fragments(input_frags) == expected
    
    def test_no_color_fragments(self):
        input_frags = [{"t": "Test"}]
        expected = [{"t": "Test"}]
        assert fragments(input_frags) == expected


class TestSafeChart:
    """Test chart data validation."""
    
    def test_normal_chart(self):
        values = [1, 2, 3, 4, 5]
        assert safe_chart(values) == [1, 2, 3, 4, 5]
    
    def test_truncate_without_icon(self):
        values = list(range(20))
        result = safe_chart(values)
        assert len(result) == 16
        assert result == list(range(16))
    
    def test_truncate_with_icon(self):
        values = list(range(20))
        result = safe_chart(values, with_icon=True)
        assert len(result) == 11
        assert result == list(range(11))
    
    def test_clamp_values(self):
        values = [-10, 300, 50]
        result = safe_chart(values)
        assert result == [0, 255, 50]
    
    def test_float_values(self):
        values = [1.5, 2.7, 3.2]
        result = safe_chart(values)
        assert result == [1, 2, 3]


class TestBuildPages:
    """Test page building utility."""
    
    def test_build_pages_with_dicts(self):
        pages = [{"text": "Page 1"}, {"text": "Page 2"}]
        result = build_pages(*pages)
        assert result == pages
    
    def test_build_pages_invalid_type(self):
        with pytest.raises(ValueError):
            build_pages("invalid")