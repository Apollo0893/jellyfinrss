"""Main application entry point for Jellyfin RSS Feed Generator."""

import sys
from src.config import Config
from src.logger import Logger
from src.jellyfin_client import JellyfinClient
from src.rss_builder import RSSBuilder
from src.app import create_app

# Application version
VERSION = "1.0.0"


def main():
    """Main application entry point.
    
    This function orchestrates the application startup:
    1. Loads configuration from environment variables
    2. Validates configuration and exits on errors
    3. Initializes logger and logs startup with version
    4. Initializes JellyfinClient and tests connection
    5. Initializes RSSBuilder
    6. Starts Flask server on configured port
    """
    # Load configuration from environment
    config = Config.load_from_env()
    
    # Validate configuration and exit on errors
    validation_errors = config.validate()
    if validation_errors:
        print("Configuration errors:", file=sys.stderr)
        for error in validation_errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)
    
    # Initialize logger and log startup with version
    Logger.log_startup(config, VERSION)
    
    # Initialize JellyfinClient
    jellyfin_client = JellyfinClient(config.jellyfin_url, config.jellyfin_api_key)
    
    # Test connection to Jellyfin server
    if not jellyfin_client.test_connection():
        Logger.log_error("Failed to connect to Jellyfin server. Please check configuration.")
        sys.exit(1)
    
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] [INFO] [STARTUP] Successfully connected to Jellyfin server", file=sys.stdout)
    
    # Initialize RSSBuilder
    rss_builder = RSSBuilder(config.jellyfin_url)
    
    # Create Flask application
    app = create_app(config, jellyfin_client, rss_builder)
    
    # Start Flask server on configured port
    print(f"[{timestamp}] [INFO] [STARTUP] Starting HTTP server on port {config.port}", file=sys.stdout)
    app.run(host='0.0.0.0', port=config.port, debug=False)


if __name__ == '__main__':
    main()
