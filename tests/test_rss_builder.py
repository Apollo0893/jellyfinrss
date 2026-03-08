"""Unit tests for RSSBuilder class."""

import pytest
from datetime import datetime, timezone
from src.rss_builder import RSSBuilder
from src.models import MediaItem


class TestRSSBuilderInitialization:
    """Tests for RSSBuilder initialization."""
    
    def test_initialization_with_url(self):
        """WHEN RSSBuilder is initialized with a URL THEN it should store the URL and create a FeedGenerator."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        assert builder.jellyfin_url == jellyfin_url
        assert builder.feed_generator is not None
    
    def test_initialization_strips_trailing_slash(self):
        """WHEN RSSBuilder is initialized with a URL ending in slash THEN it should strip the trailing slash."""
        jellyfin_url = "http://192.168.0.67:8096/"
        builder = RSSBuilder(jellyfin_url)
        
        assert builder.jellyfin_url == "http://192.168.0.67:8096"
    
    def test_feed_metadata_set_on_initialization(self):
        """WHEN RSSBuilder is initialized THEN it should set basic feed metadata."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        # Verify feed metadata is set
        assert builder.feed_generator.title() == 'Jellyfin New Content'
        assert builder.feed_generator.description() == 'Recently added content from Jellyfin'
        
        # Verify link is set
        links = builder.feed_generator.link()
        assert len(links) > 0
        assert links[0]['href'] == jellyfin_url
        assert links[0]['rel'] == 'alternate'
    
    def test_initialization_with_different_url(self):
        """WHEN RSSBuilder is initialized with a different URL THEN it should use that URL."""
        jellyfin_url = "https://jellyfin.example.com:8920"
        builder = RSSBuilder(jellyfin_url)
        
        assert builder.jellyfin_url == jellyfin_url
        
        links = builder.feed_generator.link()
        assert links[0]['href'] == jellyfin_url


class TestCreateItemEntry:
    """Tests for create_item_entry method."""
    
    def test_create_entry_with_all_fields(self):
        """WHEN create_item_entry is called with a complete MediaItem THEN it should create an RSS entry with all required fields."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="abc123",
            name="Test Movie",
            overview="A test movie description",
            date_created=datetime(2024, 1, 15, 10, 30, 0, tzinfo=timezone.utc),
            item_type="Movie"
        )
        
        builder.create_item_entry(item)
        
        # Get the RSS feed and verify entry was added
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        assert "<title>Test Movie</title>" in rss_string
        assert "<description>A test movie description</description>" in rss_string
        assert f'<link>{jellyfin_url}/web/index.html#!/details?id=abc123</link>' in rss_string
        assert '<guid isPermaLink="false">abc123</guid>' in rss_string
    
    def test_create_entry_constructs_correct_web_link(self):
        """WHEN create_item_entry is called THEN it should construct the correct Jellyfin web UI link."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="xyz789",
            name="Test Series",
            overview="A test series",
            date_created=datetime.now(timezone.utc),
            item_type="Series"
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        expected_link = f'{jellyfin_url}/web/index.html#!/details?id=xyz789'
        
        assert expected_link in rss_string
    
    def test_create_entry_sets_guid_not_permalink(self):
        """WHEN create_item_entry is called THEN it should set guid with isPermaLink='false'."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="guid123",
            name="Test Item",
            overview="Test",
            date_created=datetime.now(timezone.utc),
            item_type="Movie"
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Verify guid is set with isPermaLink="false"
        assert '<guid isPermaLink="false">guid123</guid>' in rss_string
    
    def test_create_entry_with_empty_overview(self):
        """WHEN create_item_entry is called with empty overview THEN it should still create a valid entry."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="empty123",
            name="No Description Movie",
            overview="",
            date_created=datetime.now(timezone.utc),
            item_type="Movie"
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # When description is empty, feedgen may omit it entirely (valid RSS behavior)
        assert "<title>No Description Movie</title>" in rss_string
        assert "empty123" in rss_string
    
    def test_create_multiple_entries(self):
        """WHEN create_item_entry is called multiple times THEN it should add multiple entries to the feed."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item1 = MediaItem(
            id="item1",
            name="First Movie",
            overview="First description",
            date_created=datetime(2024, 1, 1, tzinfo=timezone.utc),
            item_type="Movie"
        )
        
        item2 = MediaItem(
            id="item2",
            name="Second Movie",
            overview="Second description",
            date_created=datetime(2024, 1, 2, tzinfo=timezone.utc),
            item_type="Movie"
        )
        
        builder.create_item_entry(item1)
        builder.create_item_entry(item2)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        assert "<title>First Movie</title>" in rss_string
        assert "<title>Second Movie</title>" in rss_string
        assert "item1" in rss_string
        assert "item2" in rss_string


class TestImageURLConstruction:
    """Tests for image URL construction and embedding."""
    
    def test_create_entry_with_image_includes_thumbnail(self):
        """WHEN create_item_entry is called with an item that has an image THEN it should include media:thumbnail element."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="img123",
            name="Movie with Image",
            overview="A movie with a poster",
            date_created=datetime.now(timezone.utc),
            item_type="Movie",
            primary_image_tag="abc123def456",
            image_width=1000,
            image_height=1500
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Verify image URL is constructed correctly
        expected_image_url = f"{jellyfin_url}/Items/img123/Images/Primary"
        assert expected_image_url in rss_string
    
    def test_create_entry_constructs_correct_image_url(self):
        """WHEN create_item_entry is called with an item that has an image THEN it should construct the correct image URL."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="xyz789",
            name="Test Movie",
            overview="Test",
            date_created=datetime.now(timezone.utc),
            item_type="Movie",
            primary_image_tag="tag123",
            image_width=800,
            image_height=1200
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Image URL should be: {jellyfin_url}/Items/{id}/Images/Primary
        expected_url = "http://192.168.0.67:8096/Items/xyz789/Images/Primary"
        assert expected_url in rss_string
    
    def test_create_entry_includes_image_dimensions(self):
        """WHEN create_item_entry is called with an item that has image dimensions THEN it should include width and height."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="dim123",
            name="Movie with Dimensions",
            overview="Test",
            date_created=datetime.now(timezone.utc),
            item_type="Movie",
            primary_image_tag="tag456",
            image_width=1920,
            image_height=1080
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Verify dimensions are included (feedgen may format these differently)
        assert "1920" in rss_string
        assert "1080" in rss_string
    
    def test_create_entry_without_image_omits_thumbnail(self):
        """WHEN create_item_entry is called with an item that has no image THEN it should omit the image element."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="noimg123",
            name="Movie without Image",
            overview="No poster available",
            date_created=datetime.now(timezone.utc),
            item_type="Movie",
            primary_image_tag=None,
            image_width=None,
            image_height=None
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Verify no image URL is present
        assert "/Items/noimg123/Images/Primary" not in rss_string
        # Verify the entry still exists with other fields
        assert "<title>Movie without Image</title>" in rss_string
    
    def test_create_entry_with_image_but_no_dimensions(self):
        """WHEN create_item_entry is called with an item that has an image but no dimensions THEN it should include the image without dimensions."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="nodim123",
            name="Movie with Image No Dimensions",
            overview="Has image but no dimensions",
            date_created=datetime.now(timezone.utc),
            item_type="Movie",
            primary_image_tag="tag789",
            image_width=None,
            image_height=None
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Verify image URL is present
        expected_url = f"{jellyfin_url}/Items/nodim123/Images/Primary"
        assert expected_url in rss_string
    
    def test_create_entry_with_different_jellyfin_url(self):
        """WHEN create_item_entry is called with a different Jellyfin URL THEN it should use that URL in the image URL."""
        jellyfin_url = "https://jellyfin.example.com:8920"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="custom123",
            name="Custom URL Movie",
            overview="Test",
            date_created=datetime.now(timezone.utc),
            item_type="Movie",
            primary_image_tag="tag999",
            image_width=1000,
            image_height=1500
        )
        
        builder.create_item_entry(item)
        
        rss_string = builder.feed_generator.rss_str(pretty=True).decode('utf-8')
        
        # Verify custom URL is used
        expected_url = "https://jellyfin.example.com:8920/Items/custom123/Images/Primary"
        assert expected_url in rss_string


class TestBuildFeed:
    """Tests for build_feed method."""
    
    def test_build_feed_with_empty_list(self):
        """WHEN build_feed is called with an empty list THEN it should return a valid RSS feed with no items."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        rss_string = builder.build_feed([], feed_limit=50)
        
        # Verify it's valid RSS
        assert '<?xml version' in rss_string
        assert 'version="2.0"' in rss_string
        assert '<title>Jellyfin New Content</title>' in rss_string
        # Verify no items
        assert rss_string.count('<item>') == 0
    
    def test_build_feed_with_single_item(self):
        """WHEN build_feed is called with a single item THEN it should return a feed with that item."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="single123",
            name="Single Movie",
            overview="A single movie",
            date_created=datetime(2024, 1, 15, tzinfo=timezone.utc),
            item_type="Movie"
        )
        
        rss_string = builder.build_feed([item], feed_limit=50)
        
        # Verify the item is in the feed
        assert "<title>Single Movie</title>" in rss_string
        assert "single123" in rss_string
        assert rss_string.count('<item>') == 1
    
    def test_build_feed_with_multiple_items(self):
        """WHEN build_feed is called with multiple items THEN it should return a feed with all items."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        items = [
            MediaItem(
                id="item1",
                name="First Movie",
                overview="First",
                date_created=datetime(2024, 1, 1, tzinfo=timezone.utc),
                item_type="Movie"
            ),
            MediaItem(
                id="item2",
                name="Second Movie",
                overview="Second",
                date_created=datetime(2024, 1, 2, tzinfo=timezone.utc),
                item_type="Movie"
            ),
            MediaItem(
                id="item3",
                name="Third Movie",
                overview="Third",
                date_created=datetime(2024, 1, 3, tzinfo=timezone.utc),
                item_type="Movie"
            )
        ]
        
        rss_string = builder.build_feed(items, feed_limit=50)
        
        # Verify all items are in the feed
        assert "<title>First Movie</title>" in rss_string
        assert "<title>Second Movie</title>" in rss_string
        assert "<title>Third Movie</title>" in rss_string
        assert rss_string.count('<item>') == 3
    
    def test_build_feed_applies_limit(self):
        """WHEN build_feed is called with more items than the limit THEN it should only include the first N items."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        # Create 10 items
        items = [
            MediaItem(
                id=f"item{i}",
                name=f"Movie {i}",
                overview=f"Description {i}",
                date_created=datetime(2024, 1, i+1, tzinfo=timezone.utc),
                item_type="Movie"
            )
            for i in range(10)
        ]
        
        # Apply limit of 5
        rss_string = builder.build_feed(items, feed_limit=5)
        
        # Verify only first 5 items are included
        assert rss_string.count('<item>') == 5
        assert "<title>Movie 0</title>" in rss_string
        assert "<title>Movie 4</title>" in rss_string
        # Verify items 5-9 are not included
        assert "<title>Movie 5</title>" not in rss_string
        assert "<title>Movie 9</title>" not in rss_string
    
    def test_build_feed_with_limit_larger_than_items(self):
        """WHEN build_feed is called with a limit larger than the number of items THEN it should include all items."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        items = [
            MediaItem(
                id="item1",
                name="Movie 1",
                overview="First",
                date_created=datetime(2024, 1, 1, tzinfo=timezone.utc),
                item_type="Movie"
            ),
            MediaItem(
                id="item2",
                name="Movie 2",
                overview="Second",
                date_created=datetime(2024, 1, 2, tzinfo=timezone.utc),
                item_type="Movie"
            )
        ]
        
        # Limit is 50 but only 2 items
        rss_string = builder.build_feed(items, feed_limit=50)
        
        # Verify both items are included
        assert rss_string.count('<item>') == 2
        assert "<title>Movie 1</title>" in rss_string
        assert "<title>Movie 2</title>" in rss_string
    
    def test_build_feed_returns_valid_rss_xml(self):
        """WHEN build_feed is called THEN it should return valid RSS 2.0 XML."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        item = MediaItem(
            id="valid123",
            name="Valid Movie",
            overview="Valid description",
            date_created=datetime(2024, 1, 15, tzinfo=timezone.utc),
            item_type="Movie"
        )
        
        rss_string = builder.build_feed([item], feed_limit=50)
        
        # Verify RSS 2.0 structure
        assert '<?xml version' in rss_string
        assert 'version="2.0"' in rss_string
        assert '<channel>' in rss_string
        assert '</channel>' in rss_string
        assert '</rss>' in rss_string
    
    def test_build_feed_with_items_with_images(self):
        """WHEN build_feed is called with items that have images THEN it should include image elements."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        items = [
            MediaItem(
                id="img1",
                name="Movie with Image",
                overview="Has image",
                date_created=datetime(2024, 1, 1, tzinfo=timezone.utc),
                item_type="Movie",
                primary_image_tag="tag123",
                image_width=1000,
                image_height=1500
            ),
            MediaItem(
                id="img2",
                name="Movie without Image",
                overview="No image",
                date_created=datetime(2024, 1, 2, tzinfo=timezone.utc),
                item_type="Movie",
                primary_image_tag=None
            )
        ]
        
        rss_string = builder.build_feed(items, feed_limit=50)
        
        # Verify image URL is present for first item
        assert "/Items/img1/Images/Primary" in rss_string
        # Verify no image URL for second item
        assert "/Items/img2/Images/Primary" not in rss_string
    
    def test_build_feed_preserves_item_order(self):
        """WHEN build_feed is called with items in a specific order THEN it should preserve that order in the feed."""
        jellyfin_url = "http://192.168.0.67:8096"
        builder = RSSBuilder(jellyfin_url)
        
        # Items in descending date order (newest first)
        items = [
            MediaItem(
                id="newest",
                name="Newest Movie",
                overview="Most recent",
                date_created=datetime(2024, 1, 3, tzinfo=timezone.utc),
                item_type="Movie"
            ),
            MediaItem(
                id="middle",
                name="Middle Movie",
                overview="Middle",
                date_created=datetime(2024, 1, 2, tzinfo=timezone.utc),
                item_type="Movie"
            ),
            MediaItem(
                id="oldest",
                name="Oldest Movie",
                overview="Oldest",
                date_created=datetime(2024, 1, 1, tzinfo=timezone.utc),
                item_type="Movie"
            )
        ]
        
        rss_string = builder.build_feed(items, feed_limit=50)
        
        # Verify all items are present
        assert "Newest Movie" in rss_string
        assert "Middle Movie" in rss_string
        assert "Oldest Movie" in rss_string
        
        # Verify order is preserved (items should appear in the order they were added)
        # Note: feedgen adds items in the order they're created, so first item appears first
        newest_pos = rss_string.find("Newest Movie")
        middle_pos = rss_string.find("Middle Movie")
        oldest_pos = rss_string.find("Oldest Movie")
        
        assert newest_pos < middle_pos < oldest_pos
