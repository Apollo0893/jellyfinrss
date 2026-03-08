"""Data models for Jellyfin RSS Feed Generator."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class MediaItem:
    """Represents a media item retrieved from Jellyfin.
    
    Attributes:
        id: Jellyfin item ID (GUID)
        name: Display name of the media item
        overview: Description/synopsis of the media item
        date_created: When the item was added to Jellyfin
        item_type: Type of media ("Movie", "Series", or "Episode")
        primary_image_tag: Optional image identifier for the poster
        image_width: Optional width of the primary image in pixels
        image_height: Optional height of the primary image in pixels
    """
    
    id: str
    name: str
    overview: str
    date_created: datetime
    item_type: str
    primary_image_tag: Optional[str] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None


@dataclass
class FeedConfig:
    """Configuration for feed generation.
    
    Attributes:
        days_back: How many days of content to include in the feed
        max_items: Maximum number of items to include in the feed
    """
    
    days_back: int
    max_items: int
