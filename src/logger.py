"""Structured logging for Jellyfin RSS Feed Generator."""

import sys
from datetime import datetime
from typing import Optional


class Logger:
    """Structured logger with consistent formatting."""
    
    @staticmethod
    def log_startup(config: 'Config', version: str) -> None:
        """Log application startup with configuration.
        
        Args:
            config: Configuration object
            version: Application version string
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] [INFO] [STARTUP] Jellyfin RSS Feed Generator v{version}", file=sys.stdout)
        print(f"[{timestamp}] [INFO] [STARTUP] Jellyfin URL: {config.jellyfin_url}", file=sys.stdout)
        print(f"[{timestamp}] [INFO] [STARTUP] Feed days: {config.feed_days}", file=sys.stdout)
        print(f"[{timestamp}] [INFO] [STARTUP] Feed limit: {config.feed_limit}", file=sys.stdout)
        print(f"[{timestamp}] [INFO] [STARTUP] Port: {config.port}", file=sys.stdout)
    
    @staticmethod
    def log_request(method: str, path: str, status: int) -> None:
        """Log HTTP request details.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            path: Request path
            status: HTTP response status code
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] [INFO] [REQUEST] {method} {path} - {status}", file=sys.stdout)
    
    @staticmethod
    def log_error(message: str, exception: Optional[Exception] = None) -> None:
        """Log error with timestamp and optional exception details.
        
        Args:
            message: Error message
            exception: Optional exception object for additional details
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        error_msg = f"[{timestamp}] [ERROR] [ERROR] {message}"
        
        if exception:
            error_msg += f" - {type(exception).__name__}: {str(exception)}"
        
        print(error_msg, file=sys.stdout)
