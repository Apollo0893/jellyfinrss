"""Custom exceptions for Jellyfin RSS Feed Generator."""


class JellyfinConnectionError(Exception):
    """Raised when unable to connect to the Jellyfin server."""
    pass


class JellyfinAuthenticationError(Exception):
    """Raised when authentication with the Jellyfin server fails."""
    pass
