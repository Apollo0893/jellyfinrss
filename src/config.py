"""Configuration management for Jellyfin RSS Feed Generator."""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """Configuration loaded from environment variables."""
    
    jellyfin_url: str
    jellyfin_api_key: str
    feed_days: int
    feed_limit: int
    port: int
    
    @staticmethod
    def load_from_env() -> 'Config':
        """Load configuration from environment variables.
        
        Returns:
            Config: Configuration object with values from environment
        """
        jellyfin_url = os.getenv('JELLYFIN_URL', 'http://192.168.0.67:8096')
        jellyfin_api_key = os.getenv('JELLYFIN_API_KEY', '')
        
        # Load integer values with defaults
        feed_days_str = os.getenv('FEED_DAYS', '30')
        feed_limit_str = os.getenv('FEED_LIMIT', '50')
        port_str = os.getenv('PORT', '5086')
        
        # Convert to integers (will be validated separately)
        try:
            feed_days = int(feed_days_str)
        except ValueError:
            feed_days = 30
            
        try:
            feed_limit = int(feed_limit_str)
        except ValueError:
            feed_limit = 50
            
        try:
            port = int(port_str)
        except ValueError:
            port = 5086
        
        return Config(
            jellyfin_url=jellyfin_url,
            jellyfin_api_key=jellyfin_api_key,
            feed_days=feed_days,
            feed_limit=feed_limit,
            port=port
        )
    
    def validate(self) -> list[str]:
        """Validate configuration and return list of errors.
        
        Returns:
            list[str]: List of validation error messages (empty if valid)
        """
        errors = []
        
        if not self.jellyfin_api_key:
            errors.append("JELLYFIN_API_KEY is required but not set")
        
        if self.feed_days <= 0:
            errors.append(f"FEED_DAYS must be a positive integer, got {self.feed_days}")
        
        if self.feed_limit <= 0:
            errors.append(f"FEED_LIMIT must be a positive integer, got {self.feed_limit}")
        
        return errors
