"""Tests for MCP tools"""

import pytest
from ncaa_mcp_server.tools import (
    TeamStatsTools,
    PlayerStatsTools,
    EntitiesTools,
    CacheTools,
)


@pytest.mark.asyncio
async def test_team_stats_tool_execute(mock_api_client, cache_manager, mock_config, sample_team_stats):
    """Test team stats tool execution"""
    mock_api_client.fetch_with_pagination.return_value = sample_team_stats

    tool = TeamStatsTools(mock_api_client, cache_manager, mock_config)

    arguments = {"endpoint": "game-box", "competitionIds": "38409", "teamIds": "150"}

    result = await tool.execute(arguments)

    assert result["success"] is True
    assert len(result["data"]) == 2
    assert result["metadata"]["cached"] is False
    assert result["metadata"]["recordCount"] == 2


@pytest.mark.asyncio
async def test_team_stats_tool_cached(mock_api_client, cache_manager, mock_config, sample_team_stats):
    """Test that team stats tool returns cached data on second call"""
    mock_api_client.fetch_with_pagination.return_value = sample_team_stats

    tool = TeamStatsTools(mock_api_client, cache_manager, mock_config)
    arguments = {"endpoint": "game-box", "competitionIds": "38409"}

    # First call - should fetch from API
    result1 = await tool.execute(arguments)
    assert result1["metadata"]["cached"] is False

    # Second call - should return from cache
    result2 = await tool.execute(arguments)
    assert result2["metadata"]["cached"] is True
    assert result2["data"] == result1["data"]

    # Verify API was only called once
    assert mock_api_client.fetch_with_pagination.call_count == 1


@pytest.mark.asyncio
async def test_entities_tool_competitions(mock_api_client, cache_manager, mock_config):
    """Test entities tool for competitions"""
    competitions_data = [
        {"_id": "38409", "name": "Men's Basketball 2024-2025", "gender": "M", "season": 2025}
    ]
    mock_api_client.fetch_with_pagination.return_value = competitions_data

    tool = EntitiesTools(mock_api_client, cache_manager, mock_config)
    arguments = {"endpoint": "competitions"}

    result = await tool.execute(arguments)

    assert result["success"] is True
    assert len(result["data"]) == 1
    assert result["data"][0]["_id"] == "38409"


@pytest.mark.asyncio
async def test_cache_tools_invalidate_all(cache_manager):
    """Test cache invalidation tool"""
    # Add some cache entries
    cache_manager.set("endpoint1", {}, {"data": "1"}, 10000)
    cache_manager.set("endpoint2", {}, {"data": "2"}, 10000)

    tool = CacheTools(cache_manager)
    arguments = {}

    result = await tool.execute(arguments)

    assert result["success"] is True
    assert result["operation"] == "invalidate"
    assert result["entriesCleared"] == 2


@pytest.mark.asyncio
async def test_cache_tools_get_stats(cache_manager):
    """Test cache statistics retrieval"""
    cache_manager.set("test", {}, {"data": "test"}, 10000)

    tool = CacheTools(cache_manager)
    arguments = {"get_stats": True}

    result = await tool.execute(arguments)

    assert result["success"] is True
    assert result["operation"] == "get_stats"
    assert result["stats"]["total_entries"] == 1


def test_team_stats_tool_definition(mock_api_client, cache_manager, mock_config):
    """Test team stats tool definition"""
    tool = TeamStatsTools(mock_api_client, cache_manager, mock_config)
    definition = tool.get_tool_definition()

    assert definition.name == "get_team_stats"
    assert "endpoint" in definition.inputSchema["properties"]
    assert "competitionIds" in definition.inputSchema["properties"]
    assert "endpoint" in definition.inputSchema["required"]
    assert "competitionIds" in definition.inputSchema["required"]


def test_player_stats_tool_definition(mock_api_client, cache_manager, mock_config):
    """Test player stats tool definition"""
    tool = PlayerStatsTools(mock_api_client, cache_manager, mock_config)
    definition = tool.get_tool_definition()

    assert definition.name == "get_player_stats"
    assert "playerIds" in definition.inputSchema["properties"]
