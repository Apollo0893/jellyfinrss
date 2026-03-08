"""Flask application for Jellyfin RSS Feed Generator."""

from flask import Flask, Response, request
from src.config import Config
from src.logger import Logger
from src.jellyfin_client import JellyfinClient
from src.rss_builder import RSSBuilder
from src.exceptions import JellyfinConnectionError, JellyfinAuthenticationError


def create_app(config: Config, jellyfin_client: JellyfinClient, rss_builder: RSSBuilder) -> Flask:
    """Create and configure the Flask application.
    
    Args:
        config: Configuration object with feed settings
        jellyfin_client: Initialized Jellyfin client for API queries
        rss_builder: Initialized RSS builder for feed generation
    
    Returns:
        Configured Flask application
    """
    app = Flask(__name__)
    
    # Store dependencies in app config for access in routes
    app.config['FEED_CONFIG'] = config
    app.config['JELLYFIN_CLIENT'] = jellyfin_client
    app.config['RSS_BUILDER'] = rss_builder
    
    @app.after_request
    def log_request_middleware(response):
        """Middleware to log all incoming requests with method, path, and status.
        
        Args:
            response: Flask response object
        
        Returns:
            Unmodified response object
        """
        Logger.log_request(request.method, request.path, response.status_code)
        return response
    
    @app.route('/', methods=['GET'])
    def feed_endpoint():
        """Handle GET / requests and return RSS feed.
        
        Returns:
            Response with RSS feed XML and appropriate headers
        """
        try:
            # Get dependencies from app config
            feed_config = app.config['FEED_CONFIG']
            client = app.config['JELLYFIN_CLIENT']
            builder = app.config['RSS_BUILDER']
            
            # Retrieve recent items from Jellyfin
            items = client.get_recent_items(feed_config.feed_days, feed_config.feed_limit)
            
            # Build RSS feed
            rss_xml = builder.build_feed(items, feed_config.feed_limit)
            
            # Return RSS feed with appropriate headers
            return Response(
                rss_xml,
                status=200,
                mimetype='application/rss+xml',
                headers={
                    'Cache-Control': 'max-age=300'
                }
            )
            
        except JellyfinAuthenticationError as e:
            # Log authentication error with context
            Logger.log_error(f"Authentication error generating feed: {str(e)}")
            
            # Return 503 Service Unavailable with Retry-After header
            return Response(
                "Unable to authenticate with Jellyfin server. Please check that the API key is correct.",
                status=503,
                mimetype='text/plain',
                headers={
                    'Retry-After': '60'
                }
            )
            
        except JellyfinConnectionError as e:
            # Log connection error with context
            Logger.log_error(f"Connection error generating feed: {str(e)}")
            
            # Return 503 Service Unavailable with Retry-After header
            return Response(
                "Unable to connect to Jellyfin server. Please check that the server is running and the URL is correct.",
                status=503,
                mimetype='text/plain',
                headers={
                    'Retry-After': '60'
                }
            )
            
        except Exception as e:
            # Log unexpected error with context
            Logger.log_error(f"Unexpected error generating feed", e)
            
            # Return 503 Service Unavailable with Retry-After header
            return Response(
                "Unable to generate RSS feed. Please try again later.",
                status=503,
                mimetype='text/plain',
                headers={
                    'Retry-After': '60'
                }
            )
    
    @app.route('/', methods=['POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS'])
    def method_not_allowed():
        """Handle non-GET requests to / endpoint.
        
        Returns:
            405 Method Not Allowed response
        """
        return Response(
            "Method Not Allowed. Only GET requests are supported.",
            status=405,
            mimetype='text/plain'
        )
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle requests to undefined paths.
        
        Args:
            error: Flask error object
        
        Returns:
            404 Not Found response
        """
        return Response(
            "Not Found. The RSS feed is available at /",
            status=404,
            mimetype='text/plain'
        )
    
    return app
