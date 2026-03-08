"""Tests for main application entry point."""

import sys
import pytest
from unittest.mock import patch, MagicMock, call
from src.main import main, VERSION
from src.config import Config


class TestMainEntryPoint:
    """Tests for the main() function."""
    
    @patch('src.main.create_app')
    @patch('src.main.RSSBuilder')
    @patch('src.main.JellyfinClient')
    @patch('src.main.Logger')
    @patch('src.main.Config')
    def test_main_successful_startup(self, mock_config_class, mock_logger, 
                                     mock_jellyfin_client_class, mock_rss_builder_class,
                                     mock_create_app):
        """WHEN main() is called with valid configuration THEN application starts successfully."""
        # Set up mock configuration
        mock_config = MagicMock()
        mock_config.jellyfin_url = 'http://test:8096'
        mock_config.jellyfin_api_key = 'test_key'
        mock_config.port = 5086
        mock_config.validate.return_value = []  # No validation errors
        mock_config_class.load_from_env.return_value = mock_config
        
        # Set up mock Jellyfin client
        mock_client = MagicMock()
        mock_client.test_connection.return_value = True
        mock_jellyfin_client_class.return_value = mock_client
        
        # Set up mock RSS builder
        mock_builder = MagicMock()
        mock_rss_builder_class.return_value = mock_builder
        
        # Set up mock Flask app
        mock_app = MagicMock()
        mock_create_app.return_value = mock_app
        
        # Call main
        main()
        
        # Verify configuration was loaded
        mock_config_class.load_from_env.assert_called_once()
        
        # Verify configuration was validated
        mock_config.validate.assert_called_once()
        
        # Verify logger was called with startup info
        mock_logger.log_startup.assert_called_once_with(mock_config, VERSION)
        
        # Verify Jellyfin client was initialized
        mock_jellyfin_client_class.assert_called_once_with('http://test:8096', 'test_key')
        
        # Verify connection was tested
        mock_client.test_connection.assert_called_once()
        
        # Verify RSS builder was initialized
        mock_rss_builder_class.assert_called_once_with('http://test:8096')
        
        # Verify Flask app was created
        mock_create_app.assert_called_once_with(mock_config, mock_client, mock_builder)
        
        # Verify Flask app was started
        mock_app.run.assert_called_once_with(host='0.0.0.0', port=5086, debug=False)
    
    @patch('src.main.Config')
    def test_main_exits_on_validation_errors(self, mock_config_class, capsys):
        """WHEN configuration validation fails THEN main() exits with status 1."""
        # Set up mock configuration with validation errors
        mock_config = MagicMock()
        mock_config.validate.return_value = [
            "JELLYFIN_API_KEY is required but not set",
            "FEED_DAYS must be a positive integer, got -5"
        ]
        mock_config_class.load_from_env.return_value = mock_config
        
        # Call main and expect SystemExit
        with pytest.raises(SystemExit) as exc_info:
            main()
        
        # Verify exit code is 1
        assert exc_info.value.code == 1
        
        # Verify error messages were printed
        captured = capsys.readouterr()
        assert "Configuration errors:" in captured.err
        assert "JELLYFIN_API_KEY is required but not set" in captured.err
        assert "FEED_DAYS must be a positive integer, got -5" in captured.err
    
    @patch('src.main.Logger')
    @patch('src.main.JellyfinClient')
    @patch('src.main.Config')
    def test_main_exits_on_connection_failure(self, mock_config_class, 
                                              mock_jellyfin_client_class, mock_logger):
        """WHEN Jellyfin connection test fails THEN main() exits with status 1."""
        # Set up mock configuration
        mock_config = MagicMock()
        mock_config.jellyfin_url = 'http://test:8096'
        mock_config.jellyfin_api_key = 'test_key'
        mock_config.validate.return_value = []
        mock_config_class.load_from_env.return_value = mock_config
        
        # Set up mock Jellyfin client with failed connection
        mock_client = MagicMock()
        mock_client.test_connection.return_value = False
        mock_jellyfin_client_class.return_value = mock_client
        
        # Call main and expect SystemExit
        with pytest.raises(SystemExit) as exc_info:
            main()
        
        # Verify exit code is 1
        assert exc_info.value.code == 1
        
        # Verify error was logged
        mock_logger.log_error.assert_called_with(
            "Failed to connect to Jellyfin server. Please check configuration."
        )
    
    @patch('src.main.create_app')
    @patch('src.main.RSSBuilder')
    @patch('src.main.JellyfinClient')
    @patch('src.main.Logger')
    @patch('src.main.Config')
    def test_main_initializes_components_in_correct_order(self, mock_config_class, mock_logger,
                                                         mock_jellyfin_client_class, 
                                                         mock_rss_builder_class, mock_create_app):
        """WHEN main() is called THEN components are initialized in the correct order."""
        # Set up mocks
        mock_config = MagicMock()
        mock_config.jellyfin_url = 'http://test:8096'
        mock_config.jellyfin_api_key = 'test_key'
        mock_config.port = 5086
        mock_config.validate.return_value = []
        mock_config_class.load_from_env.return_value = mock_config
        
        mock_client = MagicMock()
        mock_client.test_connection.return_value = True
        mock_jellyfin_client_class.return_value = mock_client
        
        mock_builder = MagicMock()
        mock_rss_builder_class.return_value = mock_builder
        
        mock_app = MagicMock()
        mock_create_app.return_value = mock_app
        
        # Create a manager to track call order
        manager = MagicMock()
        manager.attach_mock(mock_config_class.load_from_env, 'load_config')
        manager.attach_mock(mock_config.validate, 'validate_config')
        manager.attach_mock(mock_logger.log_startup, 'log_startup')
        manager.attach_mock(mock_jellyfin_client_class, 'create_client')
        manager.attach_mock(mock_client.test_connection, 'test_connection')
        manager.attach_mock(mock_rss_builder_class, 'create_builder')
        manager.attach_mock(mock_create_app, 'create_app')
        manager.attach_mock(mock_app.run, 'run_app')
        
        # Call main
        main()
        
        # Verify order of calls
        expected_calls = [
            call.load_config(),
            call.validate_config(),
            call.log_startup(mock_config, VERSION),
            call.create_client('http://test:8096', 'test_key'),
            call.test_connection(),
            call.create_builder('http://test:8096'),
            call.create_app(mock_config, mock_client, mock_builder),
            call.run_app(host='0.0.0.0', port=5086, debug=False)
        ]
        
        assert manager.mock_calls == expected_calls
