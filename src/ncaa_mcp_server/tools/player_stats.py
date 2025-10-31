"""Player statistics tool"""

import logging
from typing import Any, Dict

from mcp.types import Tool

logger = logging.getLogger(__name__)


class PlayerStatsTools:
    """Player statistics tool handler"""

    ENDPOINTS = {
        "game-box": "stats/player/game-box",
        "game-pbp": "stats/player/game-pbp",
        "agg-box": "stats/player/agg-box",
        "agg-pbp": "stats/player/agg-pbp",
    }

    def __init__(self, api_client: Any, cache: Any, config: Any) -> None:
        self.api_client = api_client
        self.cache = cache
        self.config = config

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="get_player_stats",
            description="""
Get NCAA basketball player statistics from CBB Analytics API.

Available endpoints:
- game-box: Player stats by game from box score data
- game-pbp: Player stats by game from play-by-play data
- agg-box: Aggregated player stats from box score data
- agg-pbp: Aggregated player stats from play-by-play data

Common fields returned (selection):
- pts: Points scored
- fgm/fga/fgPct: Field goals made/attempted/percentage
- fg3m/fg3a/fg3Pct: 3-point field goals made/attempted/percentage
- ftm/fta/ftPct: Free throws made/attempted/percentage
- orb/drb/reb: Offensive/Defensive/Total rebounds
- ast: Assists
- tov: Turnovers
- stl: Steals
- blk: Blocks
- pf: Personal fouls
- min: Minutes played
- offRtg/defRtg: Offensive/Defensive rating
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {
                        "type": "string",
                        "enum": list(self.ENDPOINTS.keys()),
                        "description": "Which player stats endpoint to query",
                    },
                    "competitionIds": {
                        "type": "string",
                        "description": "REQUIRED. Comma-separated competition IDs",
                    },
                    "conferenceIds": {"type": "string", "description": "Comma-separated conference IDs"},
                    "tournamentIds": {"type": "string", "description": "Comma-separated tournament IDs"},
                    "teamIds": {"type": "string", "description": "Comma-separated team IDs"},
                    "playerIds": {"type": "string", "description": "Comma-separated player IDs"},
                    "gameIds": {"type": "string", "description": "Comma-separated game IDs"},
                    "location": {
                        "type": "string",
                        "enum": ["all", "home", "away", "neutral"],
                        "description": "Filter by game location",
                    },
                    "exhibition": {
                        "type": "string",
                        "enum": ["all", "exhibitionOnly", "nonExhibitionOnly"],
                        "description": "Filter exhibition games",
                    },
                    "inDivision": {
                        "type": "string",
                        "enum": ["all", "true", "false"],
                        "description": "Filter by D-I opponents",
                    },
                    "splits": {
                        "type": "array",
                        "items": {"type": "string", "enum": ["l5g", "l10g", "season", "confReg"]},
                        "description": "Statistical splits (for agg endpoints only)",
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

        ttl = self.config.get_ttl("stats", endpoint_key)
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
            "location",
            "exhibition",
            "inDivision",
            "updated",
            "sortBy",
            "sortOrder",
        ]

        for param in optional_params:
            if param in arguments and arguments[param] is not None:
                params[param] = arguments[param]

        if "splits" in arguments and arguments["splits"]:
            params["splits"] = ",".join(arguments["splits"])

        return params
