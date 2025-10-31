"""Entities tool for teams, players, competitions, etc."""

import logging
from typing import Any, Dict

from mcp.types import Tool

logger = logging.getLogger(__name__)


class EntitiesTools:
    """Entities tool handler for reference data"""

    ENDPOINTS = {
        "competitions": "competitions",
        "conferences": "conferences",
        "games": "games",
        "tournaments": "tournaments",
        "teams": "teams",
        "competition-teams": "competition-teams",
        "players": "players",
        "competition-team-players": "competition-team-players",
    }

    def __init__(self, api_client: Any, cache: Any, config: Any) -> None:
        self.api_client = api_client
        self.cache = cache
        self.config = config

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="get_entities",
            description="""
Get NCAA basketball entity/reference data from CBB Analytics API.

Available endpoints:
- competitions: Competition details (season + gender combinations)
- conferences: Conference details
- games: Game details (schedules, results)
- tournaments: Tournament details
- teams: Team details
- competition-teams: Team-competition pairs (team in specific season)
- players: Player details
- competition-team-players: Player-team-competition triplets (player on team in season)

Use these endpoints to:
- Find competition IDs for specific seasons
- Look up team IDs by name
- Get player information
- Retrieve game schedules

Common use cases:
1. Get current season competition ID: endpoint='competitions', sortBy='season', sortOrder='desc'
2. Find team by conference: endpoint='teams', conferenceIds='...'
3. Get team roster: endpoint='competition-team-players', competitionIds='...', teamIds='...'
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {
                        "type": "string",
                        "enum": list(self.ENDPOINTS.keys()),
                        "description": "Which entity endpoint to query",
                    },
                    "competitionIds": {
                        "type": "string",
                        "description": "Comma-separated competition IDs (required for some endpoints)",
                    },
                    "conferenceIds": {"type": "string", "description": "Comma-separated conference IDs"},
                    "tournamentIds": {"type": "string", "description": "Comma-separated tournament IDs"},
                    "teamIds": {"type": "string", "description": "Comma-separated team IDs"},
                    "playerIds": {"type": "string", "description": "Comma-separated player IDs"},
                    "gameIds": {"type": "string", "description": "Comma-separated game IDs"},
                    "divisionIds": {
                        "type": "string",
                        "description": "Comma-separated division IDs (1, 2, or 3)",
                    },
                    "updated": {"type": "string", "description": "ISO date string for incremental updates"},
                    "sortBy": {"type": "string", "description": "Field to sort by"},
                    "sortOrder": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "description": "Sort direction",
                    },
                },
                "required": ["endpoint"],
            },
        )

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool"""
        endpoint_key = arguments["endpoint"]
        endpoint_path = self.ENDPOINTS[endpoint_key]
        params = self._build_params(arguments)

        cached_data = self.cache.get(endpoint_path, params)
        if cached_data is not None:
            logger.info(f"Returning cached data for {endpoint_path}")
            return {
                "success": True,
                "data": cached_data,
                "metadata": {
                    "endpoint": endpoint_path,
                    "recordCount": len(cached_data),
                    "cached": True,
                    "parameters": params,
                },
            }

        logger.info(f"Fetching fresh data from {endpoint_path}")
        data = await self.api_client.fetch_with_pagination(endpoint_path, params)

        ttl = self.config.get_ttl("entities", endpoint_key)
        self.cache.set(endpoint_path, params, data, ttl)

        return {
            "success": True,
            "data": data,
            "metadata": {
                "endpoint": endpoint_path,
                "recordCount": len(data),
                "cached": False,
                "parameters": params,
            },
        }

    def _build_params(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Build query parameters from arguments"""
        params: Dict[str, Any] = {}

        optional_params = [
            "competitionIds",
            "conferenceIds",
            "tournamentIds",
            "teamIds",
            "playerIds",
            "gameIds",
            "divisionIds",
            "updated",
            "sortBy",
            "sortOrder",
        ]

        for param in optional_params:
            if param in arguments and arguments[param] is not None:
                params[param] = arguments[param]

        return params
