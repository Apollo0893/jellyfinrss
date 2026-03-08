"""Pytest configuration and fixtures."""

import pytest
import requests_mock as rm


@pytest.fixture
def requests_mock():
    """Provide a requests_mock fixture for mocking HTTP requests."""
    with rm.Mocker() as m:
        yield m
