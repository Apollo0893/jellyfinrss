"""Unit tests for JellyfinClient."""

import pytest
from src.jellyfin_client import JellyfinClient
from src.exceptions import JellyfinConnectionError, JellyfinAuthenticationError


class TestJellyfinClientInitialization:
    """Tests for JellyfinClient initialization."""
    
    def test_initialization_with_valid_parameters(self):
        """WHEN JellyfinClient is initialized with valid parameters THEN it should set up correctly."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        client = JellyfinClient(base_url, api_key)
        
        assert client.base_url == base_url
        assert client.api_key == api_key
        assert client.session is not None
    
    def test_authentication_headers_set(self):
        """WHEN JellyfinClient is initialized THEN authentication headers should be configured."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        client = JellyfinClient(base_url, api_key)
        
        assert client.session.headers['X-Emby-Token'] == api_key
        assert client.session.headers['X-Emby-Client'] == 'Jellyfin RSS Feed Generator'
        assert client.session.headers['X-Emby-Device-Name'] == 'RSS Feed Service'
    
    def test_base_url_trailing_slash_removed(self):
        """WHEN base_url has trailing slash THEN it should be removed."""
        base_url = "http://192.168.0.67:8096/"
        api_key = "test_api_key_12345"
        
        client = JellyfinClient(base_url, api_key)
        
        assert client.base_url == "http://192.168.0.67:8096"
        assert not client.base_url.endswith('/')



class TestJellyfinClientConnection:
    """Tests for JellyfinClient connection testing."""
    
    def test_connection_success(self, requests_mock):
        """WHEN Jellyfin server responds with 200 THEN test_connection should return True."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        requests_mock.get(f"{base_url}/System/Info", status_code=200, json={"ServerName": "Test"})
        
        client = JellyfinClient(base_url, api_key)
        result = client.test_connection()
        
        assert result is True
    
    def test_connection_authentication_failure_401(self, requests_mock):
        """WHEN Jellyfin server responds with 401 THEN test_connection should return False and log error."""
        base_url = "http://192.168.0.67:8096"
        api_key = "invalid_key"
        
        requests_mock.get(f"{base_url}/System/Info", status_code=401)
        
        client = JellyfinClient(base_url, api_key)
        result = client.test_connection()
        
        assert result is False
    
    def test_connection_authentication_failure_403(self, requests_mock):
        """WHEN Jellyfin server responds with 403 THEN test_connection should return False and log error."""
        base_url = "http://192.168.0.67:8096"
        api_key = "forbidden_key"
        
        requests_mock.get(f"{base_url}/System/Info", status_code=403)
        
        client = JellyfinClient(base_url, api_key)
        result = client.test_connection()
        
        assert result is False
    
    def test_connection_server_error(self, requests_mock):
        """WHEN Jellyfin server responds with 500 THEN test_connection should return False."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        requests_mock.get(f"{base_url}/System/Info", status_code=500)
        
        client = JellyfinClient(base_url, api_key)
        result = client.test_connection()
        
        assert result is False
    
    def test_connection_network_error(self, requests_mock):
        """WHEN Jellyfin server is unreachable THEN test_connection should return False and log error."""
        import requests
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        requests_mock.get(f"{base_url}/System/Info", exc=requests.exceptions.ConnectionError("Connection refused"))
        
        client = JellyfinClient(base_url, api_key)
        result = client.test_connection()
        
        assert result is False
    
    def test_connection_timeout(self, requests_mock):
        """WHEN Jellyfin server times out THEN test_connection should return False and log error."""
        import requests
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        requests_mock.get(f"{base_url}/System/Info", exc=requests.exceptions.Timeout("Request timed out"))
        
        client = JellyfinClient(base_url, api_key)
        result = client.test_connection()
        
        assert result is False



class TestJellyfinClientGetRecentItems:
    """Tests for JellyfinClient get_recent_items method."""
    
    def test_get_recent_items_success(self, requests_mock):
        """WHEN Jellyfin returns items THEN get_recent_items should parse and return MediaItem objects."""
        from datetime import datetime
        
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        mock_response = {
            "Items": [
                {
                    "Id": "item123",
                    "Name": "Test Movie",
                    "Overview": "A test movie description",
                    "DateCreated": "2024-01-15T10:30:00Z",
                    "Type": "Movie",
                    "ImageTags": {"Primary": "abc123"},
                    "PrimaryImageAspectRatio": 0.667
                },
                {
                    "Id": "item456",
                    "Name": "Test Series",
                    "Overview": "A test series description",
                    "DateCreated": "2024-01-14T08:20:00Z",
                    "Type": "Series",
                    "ImageTags": {},
                }
            ]
        }
        
        requests_mock.get(f"{base_url}/Items", status_code=200, json=mock_response)
        
        client = JellyfinClient(base_url, api_key)
        items = client.get_recent_items(days=30, limit=50)
        
        assert len(items) == 2
        assert items[0].id == "item123"
        assert items[0].name == "Test Movie"
        assert items[0].overview == "A test movie description"
        assert items[0].item_type == "Movie"
        assert items[0].primary_image_tag == "abc123"
        assert items[0].image_width == 200  # 300 * 0.667
        assert items[0].image_height == 300
        
        assert items[1].id == "item456"
        assert items[1].name == "Test Series"
        assert items[1].primary_image_tag is None
        assert items[1].image_width is None
    
    def test_get_recent_items_empty_response(self, requests_mock):
        """WHEN Jellyfin returns no items THEN get_recent_items should return empty list."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        mock_response = {"Items": []}
        
        requests_mock.get(f"{base_url}/Items", status_code=200, json=mock_response)
        
        client = JellyfinClient(base_url, api_key)
        items = client.get_recent_items(days=30, limit=50)
        
        assert items == []
    
    def test_get_recent_items_authentication_failure(self, requests_mock):
        """WHEN authentication fails THEN get_recent_items should raise JellyfinAuthenticationError."""
        base_url = "http://192.168.0.67:8096"
        api_key = "invalid_key"
        
        requests_mock.get(f"{base_url}/Items", status_code=401)
        
        client = JellyfinClient(base_url, api_key)
        
        with pytest.raises(JellyfinAuthenticationError) as exc_info:
            client.get_recent_items(days=30, limit=50)
        
        assert "Authentication failed" in str(exc_info.value)
        assert "401" in str(exc_info.value)
    
    def test_get_recent_items_authentication_failure_403(self, requests_mock):
        """WHEN authentication fails with 403 THEN get_recent_items should raise JellyfinAuthenticationError."""
        base_url = "http://192.168.0.67:8096"
        api_key = "forbidden_key"
        
        requests_mock.get(f"{base_url}/Items", status_code=403)
        
        client = JellyfinClient(base_url, api_key)
        
        with pytest.raises(JellyfinAuthenticationError) as exc_info:
            client.get_recent_items(days=30, limit=50)
        
        assert "Authentication failed" in str(exc_info.value)
        assert "403" in str(exc_info.value)
    
    def test_get_recent_items_server_error(self, requests_mock):
        """WHEN server returns error THEN get_recent_items should raise JellyfinConnectionError."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        requests_mock.get(f"{base_url}/Items", status_code=500)
        
        client = JellyfinClient(base_url, api_key)
        
        with pytest.raises(JellyfinConnectionError) as exc_info:
            client.get_recent_items(days=30, limit=50)
        
        assert "Failed to retrieve items" in str(exc_info.value)
        assert "500" in str(exc_info.value)
    
    def test_get_recent_items_connection_error(self, requests_mock):
        """WHEN connection fails THEN get_recent_items should raise JellyfinConnectionError."""
        import requests
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        requests_mock.get(f"{base_url}/Items", exc=requests.exceptions.ConnectionError("Connection refused"))
        
        client = JellyfinClient(base_url, api_key)
        
        with pytest.raises(JellyfinConnectionError) as exc_info:
            client.get_recent_items(days=30, limit=50)
        
        assert "Connection error" in str(exc_info.value)
    
    def test_get_recent_items_query_parameters(self, requests_mock):
        """WHEN get_recent_items is called THEN correct query parameters should be sent."""
        from datetime import datetime, timedelta
        
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        mock_response = {"Items": []}
        requests_mock.get(f"{base_url}/Items", status_code=200, json=mock_response)
        
        client = JellyfinClient(base_url, api_key)
        client.get_recent_items(days=7, limit=25)
        
        # Check that the request was made with correct parameters
        assert requests_mock.called
        request = requests_mock.last_request
        # Note: requests library lowercases query parameter keys
        assert request.qs['sortby'] == ['datecreated']
        assert request.qs['sortorder'] == ['descending']
        assert request.qs['recursive'] == ['true']
        assert request.qs['includeitemtypes'] == ['movie,series,episode']
        assert request.qs['fields'] == ['overview,primaryimageaspectratio']
        assert request.qs['limit'] == ['25']
        assert 'mindatelastsaved' in request.qs
    
    def test_get_recent_items_missing_optional_fields(self, requests_mock):
        """WHEN items have missing optional fields THEN get_recent_items should handle gracefully."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        mock_response = {
            "Items": [
                {
                    "Id": "item789",
                    "Name": "Minimal Item",
                    "DateCreated": "2024-01-15T10:30:00Z",
                }
            ]
        }
        
        requests_mock.get(f"{base_url}/Items", status_code=200, json=mock_response)
        
        client = JellyfinClient(base_url, api_key)
        items = client.get_recent_items(days=30, limit=50)
        
        assert len(items) == 1
        assert items[0].id == "item789"
        assert items[0].name == "Minimal Item"
        assert items[0].overview == ""
        assert items[0].item_type == ""
        assert items[0].primary_image_tag is None
    
    def test_get_recent_items_invalid_item_skipped(self, requests_mock):
        """WHEN an item has invalid data THEN it should be skipped and other items processed."""
        base_url = "http://192.168.0.67:8096"
        api_key = "test_api_key_12345"
        
        mock_response = {
            "Items": [
                {
                    "Id": "valid_item",
                    "Name": "Valid Item",
                    "DateCreated": "2024-01-15T10:30:00Z",
                },
                {
                    # Missing required Id field
                    "Name": "Invalid Item",
                    "DateCreated": "2024-01-14T10:30:00Z",
                },
                {
                    "Id": "another_valid",
                    "Name": "Another Valid",
                    "DateCreated": "2024-01-13T10:30:00Z",
                }
            ]
        }
        
        requests_mock.get(f"{base_url}/Items", status_code=200, json=mock_response)
        
        client = JellyfinClient(base_url, api_key)
        items = client.get_recent_items(days=30, limit=50)
        
        # Should have 2 valid items, invalid one skipped
        assert len(items) == 2
        assert items[0].id == "valid_item"
        assert items[1].id == "another_valid"
