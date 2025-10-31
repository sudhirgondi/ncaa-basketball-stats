"""Possessions and chances tool"""

import logging
from typing import Any, Dict

from mcp.types import Tool

logger = logging.getLogger(__name__)


class PossessionsTools:
    """Possessions and chances tool handler"""

    ENDPOINTS = {
        "possessions": "stats/possessions",
        "chances": "stats/chances",
    }

    def __init__(self, api_client: Any, cache: Any, config: Any) -> None:
        self.api_client = api_client
        self.cache = cache
        self.config = config

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="get_possessions_chances",
            description="""
Get NCAA basketball possession and chance level data from CBB Analytics API.

Available endpoints:
- possessions: One row per possession (sequence of play by one team)
- chances: One row per chance (opportunity to score within a possession)

These endpoints return granular, play-by-play level data.

Note: These endpoints can return large amounts of data. It's recommended to:
- Filter by specific games (gameIds parameter)
- Filter by team (teamIds parameter)
- Use the updated parameter for incremental data fetching

Common fields returned:
- possNum: Possession number
- chanceNum: Chance number (for chances endpoint)
- startTime/endTime: Timing information
- startType/endType: How possession/chance started/ended
- pts: Points scored
- duration: Length in seconds
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {
                        "type": "string",
                        "enum": list(self.ENDPOINTS.keys()),
                        "description": "Which endpoint to query",
                    },
                    "competitionIds": {
                        "type": "string",
                        "description": "REQUIRED. Comma-separated competition IDs",
                    },
                    "conferenceIds": {"type": "string", "description": "Comma-separated conference IDs"},
                    "teamIds": {"type": "string", "description": "Comma-separated team IDs"},
                    "gameIds": {
                        "type": "string",
                        "description": "Comma-separated game IDs (recommended to limit data volume)",
                    },
                    "updated": {"type": "string", "description": "ISO date string for incremental updates"},
                    "sortBy": {"type": "string", "description": "Field to sort by"},
                    "sortOrder": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "description": "Sort direction",
                    },
                },
                "required": ["endpoint", "competitionIds"],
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

        ttl = self.config.get_ttl("possessions", endpoint_key)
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
            "teamIds",
            "gameIds",
            "updated",
            "sortBy",
            "sortOrder",
        ]

        for param in optional_params:
            if param in arguments and arguments[param] is not None:
                params[param] = arguments[param]

        return params
