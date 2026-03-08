"""RSS feed builder for Jellyfin media items."""

from feedgen.feed import FeedGenerator
from typing import List
from datetime import datetime, timezone
from src.models import MediaItem


class RSSBuilder:
    """Transforms Jellyfin media items into RSS 2.0 format.
    
    This class handles the generation of RSS feeds from Jellyfin media items,
    including proper formatting of metadata and image URLs.
    
    Attributes:
        jellyfin_url: Base URL of the Jellyfin server for constructing image links
        feed_generator: FeedGenerator instance for RSS creation
    """
    
    def __init__(self, jellyfin_url: str):
        """Initialize the RSSBuilder with Jellyfin server URL.
        
        Args:
            jellyfin_url: Base URL of the Jellyfin server (e.g., "http://192.168.0.67:8096")
        """
        self.jellyfin_url = jellyfin_url.rstrip('/')
        self.feed_generator = FeedGenerator()
        
        # Set up basic feed metadata
        self.feed_generator.title('Jellyfin New Content')
        self.feed_generator.link(href=self.jellyfin_url, rel='alternate')
        self.feed_generator.description('Recently added content from Jellyfin')
        self.feed_generator.lastBuildDate(datetime.now(timezone.utc))
    
    def create_item_entry(self, item: MediaItem) -> None:
        """Transform a MediaItem into an RSS entry and add it to the feed.
        
        Creates an RSS entry with title, description, link, guid, and pubDate.
        The link points to the Jellyfin web UI details page for the item.
        If the item has a primary image, adds a media:thumbnail element with URL and dimensions.
        
        Args:
            item: MediaItem to transform into an RSS entry
        """
        entry = self.feed_generator.add_entry()
        
        # Set required RSS fields
        entry.title(item.name)
        entry.description(item.overview)
        
        # Construct Jellyfin web UI link
        web_link = f"{self.jellyfin_url}/web/index.html#!/details?id={item.id}"
        entry.link(href=web_link)
        
        # Set guid with isPermaLink="false" since it's not a URL
        entry.guid(item.id, permalink=False)
        
        # Set publication date
        entry.pubDate(item.date_created)
        
        # Add image if available
        if item.primary_image_tag is not None:
            # Construct image URL: {jellyfin_url}/Items/{id}/Images/Primary
            image_url = f"{self.jellyfin_url}/Items/{item.id}/Images/Primary"
            
            # Add media:thumbnail element with URL and dimensions
            # feedgen uses enclosure for media content
            if item.image_width and item.image_height:
                entry.enclosure(url=image_url, length='0', type='image/jpeg')
                # Store dimensions in entry for media:thumbnail extension
                entry.load_extension('media')
                entry.media.thumbnail({'url': image_url, 'width': str(item.image_width), 'height': str(item.image_height)})
            else:
                # Add image without dimensions
                entry.enclosure(url=image_url, length='0', type='image/jpeg')
                entry.load_extension('media')
                entry.media.thumbnail({'url': image_url})
    
    def build_feed(self, items: List[MediaItem], feed_limit: int) -> str:
        """Generate RSS 2.0 XML string from a list of MediaItem objects.
        
        This method orchestrates the feed generation process by:
        1. Applying the feed limit (keeping only the newest items)
        2. Creating RSS entries for each item
        3. Generating the final RSS 2.0 XML string
        
        Args:
            items: List of MediaItem objects to include in the feed (should be pre-sorted newest first)
            feed_limit: Maximum number of items to include in the feed
        
        Returns:
            RSS 2.0 XML string
        """
        # Create a fresh feed generator for this build
        self.feed_generator = FeedGenerator()
        self.feed_generator.title('Jellyfin New Content')
        self.feed_generator.link(href=self.jellyfin_url, rel='alternate')
        self.feed_generator.description('Recently added content from Jellyfin')
        self.feed_generator.lastBuildDate(datetime.now(timezone.utc))
        
        # Apply feed limit - keep only the newest items (first N items)
        limited_items = items[:feed_limit] if len(items) > feed_limit else items
        
        # Create RSS entries for each item in reverse order
        # feedgen outputs items in reverse order of addition (LIFO - last in, first out)
        # Since input is sorted newest first and we want newest first in output,
        # we add items in reverse order (oldest first) so feedgen reverses them back to newest first
        for item in reversed(limited_items):
            self.create_item_entry(item)
        
        # Generate and return RSS 2.0 XML string
        return self.feed_generator.rss_str(pretty=True).decode('utf-8')

