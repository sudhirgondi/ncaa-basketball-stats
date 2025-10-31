"""Pytest configuration and fixtures"""

import pytest
from unittest.mock import Mock, AsyncMock
from ncaa_mcp_server.config import Config
from ncaa_mcp_server.cache import CacheManager
from ncaa_mcp_server.api_client import CBBAnalyticsClient


@pytest.fixture
def mock_config():
    """Mock configuration"""
    config = Mock(spec=Config)
    config.api_key = "test_api_key"
    config.base_url = "https://test.cbbanalytics.com/v1"
    config.max_page_fetch_limit = 10000
    config.api_page_size = 1000
    config.log_level = "DEBUG"

    # Mock cache TTL retrieval
    def get_ttl(category, endpoint):
        return 3600000  # 1 hour default

    config.get_ttl = Mock(side_effect=get_ttl)
    return config


@pytest.fixture
def cache_manager():
    """Real cache manager instance"""
    return CacheManager()


@pytest.fixture
def mock_api_client(mock_config):
    """Mock API client"""
    client = Mock(spec=CBBAnalyticsClient)
    client.config = mock_config
    client.fetch_with_pagination = AsyncMock(return_value=[])
    return client


@pytest.fixture
def sample_team_stats():
    """Sample team statistics data"""
    return [
        {
            "_id": "game1_team1",
            "gameId": "game1",
            "teamId": "team1",
            "pts": 75,
            "fgm": 28,
            "fga": 60,
            "fgPct": 0.467,
            "fg3m": 8,
            "fg3a": 20,
            "fg3Pct": 0.400,
            "ast": 18,
            "reb": 35,
            "tov": 12,
        },
        {
            "_id": "game1_team2",
            "gameId": "game1",
            "teamId": "team2",
            "pts": 72,
            "fgm": 26,
            "fga": 58,
            "fgPct": 0.448,
            "fg3m": 6,
            "fg3a": 18,
            "fg3Pct": 0.333,
            "ast": 15,
            "reb": 32,
            "tov": 15,
        },
    ]
