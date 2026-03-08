"""Unit tests for Flask application."""

import pytest
from datetime import datetime
from src.app import create_app
from src.config import Config
from src.jellyfin_client import JellyfinClient
from src.rss_builder import RSSBuilder
from src.models import MediaItem
from src.exceptions import JellyfinConnectionError, JellyfinAuthenticationError


@pytest.fixture
def config():
    """Create a test configuration."""
    return Config(
        jellyfin_url='http://test-jellyfin:8096',
        jellyfin_api_key='test-api-key',
        feed_days=30,
        feed_limit=50,
        port=5086
    )


@pytest.fixture
def jellyfin_client(config):
    """Create a test Jellyfin client."""
    return JellyfinClient(config.jellyfin_url, config.jellyfin_api_key)


@pytest.fixture
def rss_builder(config):
    """Create a test RSS builder."""
    return RSSBuilder(config.jellyfin_url)


@pytest.fixture
def app(config, jellyfin_client, rss_builder):
    """Create a test Flask application."""
    return create_app(config, jellyfin_client, rss_builder)


@pytest.fixture
def client(app):
    """Create a test client for the Flask application."""
    return app.test_client()


def test_get_root_returns_405_for_post(client):
    """Test that POST / returns 405 Method Not Allowed."""
    response = client.post('/')
    assert response.status_code == 405
    assert response.mimetype == 'text/plain'
    assert b'Method Not Allowed' in response.data


def test_get_root_returns_405_for_put(client):
    """Test that PUT / returns 405 Method Not Allowed."""
    response = client.put('/')
    assert response.status_code == 405
    assert response.mimetype == 'text/plain'


def test_get_root_returns_405_for_delete(client):
    """Test that DELETE / returns 405 Method Not Allowed."""
    response = client.delete('/')
    assert response.status_code == 405
    assert response.mimetype == 'text/plain'


def test_undefined_path_returns_404(client):
    """Test that requests to undefined paths return 404."""
    response = client.get('/undefined')
    assert response.status_code == 404
    assert response.mimetype == 'text/plain'
    assert b'Not Found' in response.data


def test_another_undefined_path_returns_404(client):
    """Test that requests to another undefined path return 404."""
    response = client.get('/some/other/path')
    assert response.status_code == 404
    assert response.mimetype == 'text/plain'


def test_post_to_undefined_path_returns_404(client):
    """Test that POST to undefined path returns 404."""
    response = client.post('/undefined')
    assert response.status_code == 404


def test_get_root_returns_rss_feed_with_correct_headers(client, monkeypatch):
    """Test that GET / returns RSS feed with correct Content-Type and Cache-Control headers."""
    from datetime import timezone
    
    # Mock get_recent_items to return test data
    test_items = [
        MediaItem(
            id='test-id-1',
            name='Test Movie',
            overview='A test movie',
            date_created=datetime(2024, 1, 1, 12, 0, 0, tzinfo=timezone.utc),
            item_type='Movie',
            primary_image_tag='test-tag',
            image_width=1920,
            image_height=1080
        )
    ]
    
    def mock_get_recent_items(self, days, limit):
        return test_items
    
    # Patch the get_recent_items method
    monkeypatch.setattr(
        'src.jellyfin_client.JellyfinClient.get_recent_items',
        mock_get_recent_items
    )
    
    # Make request
    response = client.get('/')
    
    # Verify response
    assert response.status_code == 200
    assert response.mimetype == 'application/rss+xml'
    assert response.headers.get('Cache-Control') == 'max-age=300'
    assert b'<?xml version' in response.data
    assert b'version="2.0"' in response.data  # RSS 2.0 version attribute



def test_get_root_returns_503_on_connection_error(client, monkeypatch):
    """Test that GET / returns 503 when Jellyfin connection fails."""
    
    def mock_get_recent_items(self, days, limit):
        raise JellyfinConnectionError("Unable to connect to server")
    
    # Patch the get_recent_items method
    monkeypatch.setattr(
        'src.jellyfin_client.JellyfinClient.get_recent_items',
        mock_get_recent_items
    )
    
    # Make request
    response = client.get('/')
    
    # Verify response
    assert response.status_code == 503
    assert response.mimetype == 'text/plain'
    assert response.headers.get('Retry-After') == '60'
    assert b'Unable to connect to Jellyfin server' in response.data


def test_get_root_returns_503_on_authentication_error(client, monkeypatch):
    """Test that GET / returns 503 when Jellyfin authentication fails."""
    
    def mock_get_recent_items(self, days, limit):
        raise JellyfinAuthenticationError("Authentication failed: 401 - Invalid API key")
    
    # Patch the get_recent_items method
    monkeypatch.setattr(
        'src.jellyfin_client.JellyfinClient.get_recent_items',
        mock_get_recent_items
    )
    
    # Make request
    response = client.get('/')
    
    # Verify response
    assert response.status_code == 503
    assert response.mimetype == 'text/plain'
    assert response.headers.get('Retry-After') == '60'
    assert b'Unable to authenticate with Jellyfin server' in response.data


def test_get_root_returns_503_on_unexpected_error(client, monkeypatch):
    """Test that GET / returns 503 on unexpected errors."""
    
    def mock_get_recent_items(self, days, limit):
        raise ValueError("Unexpected error")
    
    # Patch the get_recent_items method
    monkeypatch.setattr(
        'src.jellyfin_client.JellyfinClient.get_recent_items',
        mock_get_recent_items
    )
    
    # Make request
    response = client.get('/')
    
    # Verify response
    assert response.status_code == 503
    assert response.mimetype == 'text/plain'
    assert response.headers.get('Retry-After') == '60'
    assert b'Unable to generate RSS feed' in response.data



def test_request_logging_middleware_logs_all_requests(client, capsys):
    """Test that the middleware logs all incoming requests with method, path, and status."""
    # Make a successful GET request
    client.get('/')
    
    # Capture stdout
    captured = capsys.readouterr()
    
    # Verify log entry contains method, path, and status
    assert '[INFO] [REQUEST] GET / - 200' in captured.out or '[INFO] [REQUEST] GET / - 503' in captured.out
    
    # Make a 404 request
    client.get('/undefined')
    
    # Capture stdout again
    captured = capsys.readouterr()
    
    # Verify log entry for 404
    assert '[INFO] [REQUEST] GET /undefined - 404' in captured.out
    
    # Make a 405 request
    client.post('/')
    
    # Capture stdout again
    captured = capsys.readouterr()
    
    # Verify log entry for 405
    assert '[INFO] [REQUEST] POST / - 405' in captured.out


def test_middleware_logs_before_returning_response(client, capsys):
    """Test that middleware logs the request before the response is returned."""
    # Make a request
    response = client.get('/undefined')
    
    # Capture stdout
    captured = capsys.readouterr()
    
    # Verify the response was returned
    assert response.status_code == 404
    
    # Verify the log was written
    assert '[INFO] [REQUEST] GET /undefined - 404' in captured.out
