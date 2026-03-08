# Jellyfin RSS Feed Generator

A lightweight containerized service that generates RSS 2.0 feeds from your Jellyfin media server, allowing you to stay updated on newly added content through your favorite RSS reader.

## Features

- **Real-time RSS Feed Generation**: Queries Jellyfin on-demand to generate up-to-date RSS feeds
- **Rich Media Metadata**: Includes titles, descriptions, publication dates, and poster images
- **Configurable Time Windows**: Control how many days of recent content to include
- **Docker-Ready**: Fully containerized for easy deployment via Docker CLI or Portainer
- **Lightweight**: Built on Python 3.11-slim for minimal resource usage
- **Standards-Compliant**: Generates valid RSS 2.0 feeds with media extensions

## Quick Start

### Prerequisites

- Docker installed on your system
- A running Jellyfin server
- Jellyfin API key (generate one in Jellyfin Dashboard → API Keys)

### Docker CLI Deployment

```bash
docker build -t jellyfin-rss-feed .

docker run -d \
  --name jellyfin-rss-feed \
  -p 5086:5086 \
  -e JELLYFIN_API_KEY="your-api-key-here" \
  -e JELLYFIN_URL="http://192.168.0.67:8096" \
  --restart unless-stopped \
  jellyfin-rss-feed
```

### Portainer Stack Deployment

1. In Portainer, navigate to **Stacks** → **Add stack**
2. Name your stack (e.g., "jellyfin-rss-feed")
3. Paste the contents of `docker-compose.yml` into the web editor
4. Configure environment variables in the Portainer UI:
   - `JELLYFIN_API_KEY`: Your Jellyfin API key (required)
   - `JELLYFIN_URL`: Your Jellyfin server URL (optional, defaults to http://192.168.0.67:8096)
   - `FEED_DAYS`: Number of days of content to include (optional, defaults to 30)
   - `FEED_LIMIT`: Maximum number of items in feed (optional, defaults to 50)
5. Click **Deploy the stack**

Alternatively, use the Portainer CLI:

```bash
# Create a .env file with your configuration
cat > .env << EOF
JELLYFIN_API_KEY=your-api-key-here
JELLYFIN_URL=http://192.168.0.67:8096
FEED_DAYS=30
FEED_LIMIT=50
EOF

# Deploy with docker-compose
docker-compose up -d
```

## Configuration

All configuration is managed through environment variables:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `JELLYFIN_API_KEY` | **Yes** | None | API key for authenticating with Jellyfin. Generate in Jellyfin Dashboard → API Keys |
| `JELLYFIN_URL` | No | `http://192.168.0.67:8096` | Full URL to your Jellyfin server including protocol and port |
| `FEED_DAYS` | No | `30` | Number of days to look back for recently added content. Must be a positive integer |
| `FEED_LIMIT` | No | `50` | Maximum number of items to include in the RSS feed. Must be a positive integer |
| `PORT` | No | `5086` | Port the HTTP server listens on inside the container |

### Configuration Examples

**Minimal configuration** (uses all defaults):
```bash
docker run -d -p 5086:5086 \
  -e JELLYFIN_API_KEY="your-api-key" \
  jellyfin-rss-feed
```

**Custom configuration**:
```bash
docker run -d -p 5086:5086 \
  -e JELLYFIN_API_KEY="your-api-key" \
  -e JELLYFIN_URL="http://jellyfin.local:8096" \
  -e FEED_DAYS="14" \
  -e FEED_LIMIT="100" \
  jellyfin-rss-feed
```

## Usage

Once deployed, the RSS feed is available at:

```
http://your-server-ip:5086/
```

### Adding to RSS Readers

**Example URLs**:
- Local network: `http://192.168.0.100:5086/`
- With reverse proxy: `https://jellyfin-rss.yourdomain.com/`

### Testing with curl

```bash
# Fetch the RSS feed
curl http://localhost:5086/

# Check feed headers
curl -I http://localhost:5086/

# Pretty-print the XML
curl http://localhost:5086/ | xmllint --format -
```

### Sample RSS Output

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">
  <channel>
    <title>Jellyfin New Content</title>
    <link>http://192.168.0.67:8096</link>
    <description>Recently added content from Jellyfin</description>
    <lastBuildDate>Mon, 01 Jan 2024 12:00:00 +0000</lastBuildDate>
    <item>
      <title>Example Movie (2024)</title>
      <description>An exciting new movie added to your library.</description>
      <link>http://192.168.0.67:8096/web/index.html#!/details?id=abc123</link>
      <guid isPermaLink="false">abc123</guid>
      <pubDate>Sun, 31 Dec 2023 18:30:00 +0000</pubDate>
      <media:thumbnail url="http://192.168.0.67:8096/Items/abc123/Images/Primary" width="680" height="1000"/>
    </item>
  </channel>
</rss>
```

## Troubleshooting

### Container won't start

**Symptom**: Container exits immediately after starting

**Solution**: Check logs for configuration errors:
```bash
docker logs jellyfin-rss-feed
```

Common issues:
- Missing `JELLYFIN_API_KEY` environment variable
- Invalid `FEED_DAYS` or `FEED_LIMIT` (must be positive integers)

### HTTP 503 Service Unavailable

**Symptom**: RSS reader shows "Service Unavailable" error

**Possible causes**:
1. **Jellyfin server is unreachable**
   - Verify Jellyfin is running: `curl http://192.168.0.67:8096/System/Info`
   - Check `JELLYFIN_URL` is correct
   - Ensure network connectivity between containers

2. **Invalid API key**
   - Verify API key in Jellyfin Dashboard → API Keys
   - Check `JELLYFIN_API_KEY` environment variable is set correctly
   - Regenerate API key if necessary

3. **Jellyfin authentication failure**
   - Check container logs: `docker logs jellyfin-rss-feed`
   - Look for "401 Unauthorized" or "403 Forbidden" errors

### Empty RSS feed

**Symptom**: Feed loads but contains no items

**Possible causes**:
- No content added to Jellyfin within the configured `FEED_DAYS` window
- Increase `FEED_DAYS` to include older content: `-e FEED_DAYS="60"`
- Check Jellyfin library has content with proper metadata

### Images not loading in RSS reader

**Symptom**: Feed items appear but images are broken

**Possible causes**:
- RSS reader cannot reach Jellyfin server (check network/firewall)
- Jellyfin server requires authentication for images (check Jellyfin settings)
- Media items missing poster images in Jellyfin

### Port already in use

**Symptom**: Container fails to start with "port already allocated" error

**Solution**: Change the host port mapping:
```bash
docker run -d -p 8086:5086 \  # Use port 8086 on host instead
  -e JELLYFIN_API_KEY="your-api-key" \
  jellyfin-rss-feed
```

Then access feed at `http://localhost:8086/`

### Checking container health

```bash
# View container logs
docker logs jellyfin-rss-feed

# Follow logs in real-time
docker logs -f jellyfin-rss-feed

# Check container status
docker ps -a | grep jellyfin-rss-feed

# Test feed endpoint
curl -v http://localhost:5086/
```

## Development

### Running Tests

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src

# Run only property-based tests
pytest tests/ -v -k property
```

### Local Development

```bash
# Set environment variables
export JELLYFIN_API_KEY="your-api-key"
export JELLYFIN_URL="http://192.168.0.67:8096"

# Run the application
python -m src.main
```

### Building the Docker Image

```bash
# Build the image
docker build -t jellyfin-rss-feed .

# Build with custom tag
docker build -t myregistry/jellyfin-rss-feed:v1.0 .
```

## Architecture

The service follows a three-layer architecture:

1. **HTTP Layer** (Flask): Handles incoming requests and response formatting
2. **Jellyfin Client Layer**: Manages API authentication and communication
3. **RSS Generation Layer** (feedgen): Transforms media metadata into RSS 2.0 format

The service is stateless and queries Jellyfin on every request, ensuring the feed always reflects current library content.

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues and questions:
- Check the Troubleshooting section above
- Review container logs: `docker logs jellyfin-rss-feed`
- Open an issue on GitHub with logs and configuration details
