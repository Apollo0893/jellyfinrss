"""Jellyfin API client for retrieving media information."""

import requests
from typing import List
from datetime import datetime, timedelta
from src.models import MediaItem
from src.exceptions import JellyfinConnectionError, JellyfinAuthenticationError


class JellyfinClient:
    """Client for communicating with the Jellyfin API.
    
    This client handles authentication and querying of the Jellyfin server
    to retrieve recently added media items.
    
    Attributes:
        base_url: The base URL of the Jellyfin server
        api_key: The API key for authentication
        session: Configured requests session with authentication headers
    """
    
    def __init__(self, base_url: str, api_key: str):
        """Initialize the Jellyfin client with authentication.
        
        Args:
            base_url: The base URL of the Jellyfin server (e.g., "http://192.168.0.67:8096")
            api_key: The API key for authenticating with the Jellyfin server
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        
        # Set up requests session with authentication headers
        self.session = requests.Session()
        self.session.headers.update({
            'X-Emby-Token': self.api_key,
            'X-Emby-Client': 'Jellyfin RSS Feed Generator',
            'X-Emby-Device-Name': 'RSS Feed Service'
        })

    def test_connection(self) -> bool:
        """Test connectivity and authentication with the Jellyfin server.
        
        Uses the GET /System/Info endpoint to verify that the server is reachable
        and the API key is valid.
        
        Returns:
            True if connection and authentication succeed, False otherwise
        """
        from src.logger import Logger
        
        try:
            response = self.session.get(f"{self.base_url}/System/Info", timeout=10)
            
            if response.status_code == 200:
                return True
            elif response.status_code in (401, 403):
                Logger.log_error(f"Authentication failed: {response.status_code} - Invalid API key")
                return False
            else:
                Logger.log_error(f"Connection test failed: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            Logger.log_error(f"Connection test failed: Unable to reach Jellyfin server", e)
            return False

    def get_recent_items(self, days: int, limit: int) -> List[MediaItem]:
        """Retrieve recently added media items from Jellyfin.
        
        Queries the Jellyfin API for media items added within the specified
        number of days, sorted by date created (newest first).
        
        Args:
            days: Number of days back to query for new content
            limit: Maximum number of items to return
            
        Returns:
            List of MediaItem objects representing recently added content.
            
        Raises:
            JellyfinAuthenticationError: If authentication fails (401, 403)
            JellyfinConnectionError: If unable to connect to the server
        """
        from src.logger import Logger
        
        # Calculate the minimum date for filtering
        min_date = datetime.now() - timedelta(days=days)
        min_date_str = min_date.strftime('%Y-%m-%dT%H:%M:%S')
        
        # Build query parameters
        params = {
            'SortBy': 'DateCreated',
            'SortOrder': 'Descending',
            'Recursive': 'true',
            'IncludeItemTypes': 'Movie,Series,Episode',
            'Fields': 'Overview,PrimaryImageAspectRatio',
            'Limit': str(limit),
            'MinDateLastSaved': min_date_str
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/Items",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                items = []
                
                # Parse each item from the response
                for item_data in data.get('Items', []):
                    try:
                        # Parse the date created
                        date_str = item_data.get('DateCreated', '')
                        date_created = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        
                        # Extract image information if available
                        primary_image_tag = item_data.get('ImageTags', {}).get('Primary')
                        image_width = None
                        image_height = None
                        
                        if primary_image_tag and 'PrimaryImageAspectRatio' in item_data:
                            aspect_ratio = item_data['PrimaryImageAspectRatio']
                            # Use standard height and calculate width from aspect ratio
                            image_height = 300
                            image_width = int(image_height * aspect_ratio)
                        
                        # Create MediaItem object
                        media_item = MediaItem(
                            id=item_data['Id'],
                            name=item_data.get('Name', ''),
                            overview=item_data.get('Overview', ''),
                            date_created=date_created,
                            item_type=item_data.get('Type', ''),
                            primary_image_tag=primary_image_tag,
                            image_width=image_width,
                            image_height=image_height
                        )
                        items.append(media_item)
                        
                    except (KeyError, ValueError) as e:
                        Logger.log_error(f"Failed to parse media item {item_data.get('Id', 'unknown')}", e)
                        continue
                
                return items
                
            elif response.status_code in (401, 403):
                error_msg = f"Authentication failed: {response.status_code} - Invalid API key"
                Logger.log_error(error_msg)
                raise JellyfinAuthenticationError(error_msg)
            else:
                error_msg = f"Failed to retrieve items: {response.status_code}"
                Logger.log_error(error_msg)
                raise JellyfinConnectionError(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Connection error while retrieving items: {str(e)}"
            Logger.log_error(error_msg, e)
            raise JellyfinConnectionError(error_msg) from e
