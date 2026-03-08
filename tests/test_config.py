"""Tests for configuration management."""

import os
import pytest
from src.config import Config


class TestConfigLoading:
    """Tests for Config.load_from_env()"""
    
    def test_default_jellyfin_url(self, monkeypatch):
        """WHEN JELLYFIN_URL is not provided THEN default to http://192.168.0.67:8096"""
        monkeypatch.delenv('JELLYFIN_URL', raising=False)
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.jellyfin_url == 'http://192.168.0.67:8096'
    
    def test_custom_jellyfin_url(self, monkeypatch):
        """WHEN JELLYFIN_URL is provided THEN use that value"""
        monkeypatch.setenv('JELLYFIN_URL', 'http://custom-server:8096')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.jellyfin_url == 'http://custom-server:8096'
    
    def test_api_key_loaded(self, monkeypatch):
        """WHEN JELLYFIN_API_KEY is provided THEN load that value"""
        monkeypatch.setenv('JELLYFIN_API_KEY', 'my-secret-key')
        
        config = Config.load_from_env()
        assert config.jellyfin_api_key == 'my-secret-key'
    
    def test_default_feed_days(self, monkeypatch):
        """WHEN FEED_DAYS is not provided THEN default to 30"""
        monkeypatch.delenv('FEED_DAYS', raising=False)
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.feed_days == 30
    
    def test_custom_feed_days(self, monkeypatch):
        """WHEN FEED_DAYS is provided THEN use that value"""
        monkeypatch.setenv('FEED_DAYS', '7')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.feed_days == 7
    
    def test_default_feed_limit(self, monkeypatch):
        """WHEN FEED_LIMIT is not provided THEN default to 50"""
        monkeypatch.delenv('FEED_LIMIT', raising=False)
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.feed_limit == 50
    
    def test_custom_feed_limit(self, monkeypatch):
        """WHEN FEED_LIMIT is provided THEN use that value"""
        monkeypatch.setenv('FEED_LIMIT', '100')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.feed_limit == 100
    
    def test_default_port(self, monkeypatch):
        """WHEN PORT is not provided THEN default to 5086"""
        monkeypatch.delenv('PORT', raising=False)
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.port == 5086
    
    def test_custom_port(self, monkeypatch):
        """WHEN PORT is provided THEN use that value"""
        monkeypatch.setenv('PORT', '8080')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.port == 8080
    
    def test_invalid_feed_days_defaults_to_30(self, monkeypatch):
        """WHEN FEED_DAYS is not a valid integer THEN default to 30"""
        monkeypatch.setenv('FEED_DAYS', 'invalid')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.feed_days == 30
    
    def test_invalid_feed_limit_defaults_to_50(self, monkeypatch):
        """WHEN FEED_LIMIT is not a valid integer THEN default to 50"""
        monkeypatch.setenv('FEED_LIMIT', 'invalid')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.feed_limit == 50
    
    def test_invalid_port_defaults_to_5086(self, monkeypatch):
        """WHEN PORT is not a valid integer THEN default to 5086"""
        monkeypatch.setenv('PORT', 'invalid')
        monkeypatch.setenv('JELLYFIN_API_KEY', 'test-key')
        
        config = Config.load_from_env()
        assert config.port == 5086


class TestConfigValidation:
    """Tests for Config.validate()"""
    
    def test_valid_config(self):
        """WHEN all config values are valid THEN validation returns empty list"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='test-key',
            feed_days=30,
            feed_limit=50,
            port=5086
        )
        
        errors = config.validate()
        assert errors == []
    
    def test_missing_api_key(self):
        """WHEN JELLYFIN_API_KEY is empty THEN validation returns error"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='',
            feed_days=30,
            feed_limit=50,
            port=5086
        )
        
        errors = config.validate()
        assert len(errors) == 1
        assert 'JELLYFIN_API_KEY is required' in errors[0]
    
    def test_negative_feed_days(self):
        """WHEN FEED_DAYS is negative THEN validation returns error"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='test-key',
            feed_days=-5,
            feed_limit=50,
            port=5086
        )
        
        errors = config.validate()
        assert any('FEED_DAYS must be a positive integer' in e for e in errors)
    
    def test_zero_feed_days(self):
        """WHEN FEED_DAYS is zero THEN validation returns error"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='test-key',
            feed_days=0,
            feed_limit=50,
            port=5086
        )
        
        errors = config.validate()
        assert any('FEED_DAYS must be a positive integer' in e for e in errors)
    
    def test_negative_feed_limit(self):
        """WHEN FEED_LIMIT is negative THEN validation returns error"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='test-key',
            feed_days=30,
            feed_limit=-10,
            port=5086
        )
        
        errors = config.validate()
        assert any('FEED_LIMIT must be a positive integer' in e for e in errors)
    
    def test_zero_feed_limit(self):
        """WHEN FEED_LIMIT is zero THEN validation returns error"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='test-key',
            feed_days=30,
            feed_limit=0,
            port=5086
        )
        
        errors = config.validate()
        assert any('FEED_LIMIT must be a positive integer' in e for e in errors)
    
    def test_multiple_validation_errors(self):
        """WHEN multiple config values are invalid THEN validation returns all errors"""
        config = Config(
            jellyfin_url='http://localhost:8096',
            jellyfin_api_key='',
            feed_days=-5,
            feed_limit=0,
            port=5086
        )
        
        errors = config.validate()
        assert len(errors) == 3
        assert any('JELLYFIN_API_KEY' in e for e in errors)
        assert any('FEED_DAYS' in e for e in errors)
        assert any('FEED_LIMIT' in e for e in errors)
