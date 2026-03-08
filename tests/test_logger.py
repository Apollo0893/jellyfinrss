"""Unit tests for Logger class."""

import sys
from io import StringIO
from datetime import datetime
from unittest.mock import patch
import pytest

from src.logger import Logger
from src.config import Config


class TestLogger:
    """Test suite for Logger class."""
    
    def test_log_startup_format(self):
        """WHEN log_startup is called THEN output should follow [TIMESTAMP] [LEVEL] [COMPONENT] format"""
        config = Config(
            jellyfin_url="http://test.com:8096",
            jellyfin_api_key="test_key",
            feed_days=30,
            feed_limit=50,
            port=5086
        )
        
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_startup(config, "1.0.0")
        
        lines = output.getvalue().strip().split('\n')
        
        # Check that all lines follow the format
        for line in lines:
            assert line.startswith('[')
            assert '] [INFO] [STARTUP]' in line
    
    def test_log_startup_includes_version(self):
        """WHEN log_startup is called THEN version should be included in output"""
        config = Config(
            jellyfin_url="http://test.com:8096",
            jellyfin_api_key="test_key",
            feed_days=30,
            feed_limit=50,
            port=5086
        )
        
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_startup(config, "2.5.1")
        
        result = output.getvalue()
        assert "v2.5.1" in result
    
    def test_log_startup_includes_config(self):
        """WHEN log_startup is called THEN all config values should be logged"""
        config = Config(
            jellyfin_url="http://custom.server:9999",
            jellyfin_api_key="secret_key",
            feed_days=15,
            feed_limit=100,
            port=8080
        )
        
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_startup(config, "1.0.0")
        
        result = output.getvalue()
        assert "http://custom.server:9999" in result
        assert "Feed days: 15" in result
        assert "Feed limit: 100" in result
        assert "Port: 8080" in result
    
    def test_log_request_format(self):
        """WHEN log_request is called THEN output should follow [TIMESTAMP] [LEVEL] [COMPONENT] format"""
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_request("GET", "/", 200)
        
        result = output.getvalue().strip()
        assert result.startswith('[')
        assert '] [INFO] [REQUEST]' in result
    
    def test_log_request_includes_details(self):
        """WHEN log_request is called THEN method, path, and status should be included"""
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_request("POST", "/api/feed", 404)
        
        result = output.getvalue().strip()
        assert "POST" in result
        assert "/api/feed" in result
        assert "404" in result
    
    def test_log_error_format(self):
        """WHEN log_error is called THEN output should follow [TIMESTAMP] [ERROR] [COMPONENT] format"""
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_error("Test error message")
        
        result = output.getvalue().strip()
        assert result.startswith('[')
        assert '] [ERROR] [ERROR]' in result
        assert "Test error message" in result
    
    def test_log_error_with_exception(self):
        """WHEN log_error is called with exception THEN exception details should be included"""
        test_exception = ValueError("Invalid value provided")
        
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_error("Configuration failed", test_exception)
        
        result = output.getvalue().strip()
        assert "Configuration failed" in result
        assert "ValueError" in result
        assert "Invalid value provided" in result
    
    def test_log_error_without_exception(self):
        """WHEN log_error is called without exception THEN only message should be logged"""
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_error("Simple error message")
        
        result = output.getvalue().strip()
        assert "Simple error message" in result
        # Should not contain exception type indicators
        assert "Exception" not in result
    
    def test_timestamp_format(self):
        """WHEN any log method is called THEN timestamp should be in YYYY-MM-DD HH:MM:SS format"""
        output = StringIO()
        with patch('sys.stdout', output):
            Logger.log_error("Test")
        
        result = output.getvalue().strip()
        # Extract timestamp (between first [ and first ])
        timestamp_str = result.split(']')[0][1:]
        
        # Verify it can be parsed with expected format
        try:
            datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
            timestamp_valid = True
        except ValueError:
            timestamp_valid = False
        
        assert timestamp_valid, f"Timestamp '{timestamp_str}' does not match expected format"
    
    def test_log_request_various_methods(self):
        """WHEN log_request is called with different HTTP methods THEN all should be logged correctly"""
        methods = ["GET", "POST", "PUT", "DELETE", "PATCH"]
        
        for method in methods:
            output = StringIO()
            with patch('sys.stdout', output):
                Logger.log_request(method, "/test", 200)
            
            result = output.getvalue().strip()
            assert method in result
    
    def test_log_request_various_status_codes(self):
        """WHEN log_request is called with different status codes THEN all should be logged correctly"""
        status_codes = [200, 201, 400, 404, 500, 503]
        
        for status in status_codes:
            output = StringIO()
            with patch('sys.stdout', output):
                Logger.log_request("GET", "/", status)
            
            result = output.getvalue().strip()
            assert str(status) in result
