"""Team statistics tool"""

import logging
from typing import Any, Dict

from mcp.types import Tool

logger = logging.getLogger(__name__)


class TeamStatsTools:
    """Team statistics tool handler"""

    ENDPOINTS = {
        "period-box": "stats/team/period-box",
        "game-box": "stats/team/game-box",
        "game-pbp": "stats/team/game-pbp",
        "agg-box": "stats/team/agg-box",
        "agg-pbp": "stats/team/agg-pbp",
        "agg-by-qualifier": "stats/team/agg-by-qualifier",
    }

    def __init__(self, api_client: Any, cache: Any, config: Any) -> None:
        self.api_client = api_client
        self.cache = cache
        self.config = config

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="get_team_stats",
            description="""
Get NCAA basketball team statistics from CBB Analytics API.

Available endpoints:
- period-box: Team stats by period (half for men's, quarter for women's)
- game-box: Team stats by game from box score data
- game-pbp: Team stats by game from play-by-play data
- agg-box: Aggregated team stats from box score data
- agg-pbp: Aggregated team stats from play-by-play data
- agg-by-qualifier: Stats by possession/chance qualifiers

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

Use splits parameter for aggregated endpoints to get stats for:
- l5g: Last 5 games
- l10g: Last 10 games
- season: Full season
- confReg: Conference regular season
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {
                        "type": "string",
                        "enum": list(self.ENDPOINTS.keys()),
                        "description": "Which team stats endpoint to query",
                    },
                    "competitionIds": {
                        "type": "string",
                        "description": "REQUIRED. Comma-separated competition IDs. Example: '38409' for 2024-2025 Men's Basketball",
                    },
                    "conferenceIds": {
                        "type": "string",
                        "description": "Optional. Comma-separated conference IDs",
                    },
                    "tournamentIds": {
                        "type": "string",
                        "description": "Optional. Comma-separated tournament IDs",
                    },
                    "teamIds": {
                        "type": "string",
                        "description": "Optional. Comma-separated team IDs",
                    },
                    "gameIds": {
                        "type": "string",
                        "description": "Optional. Comma-separated game IDs",
                    },
                    "teamOrOpponent": {
                        "type": "string",
                        "enum": ["all", "team", "opponent"],
                        "description": "Return team stats, opponent stats, or both",
                    },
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
                    "updated": {
                        "type": "string",
                        "description": "ISO date string for incremental updates (e.g., '2024-01-15T10:00:00Z')",
                    },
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

        # Build query parameters
        params = self._build_params(arguments)

        # Check cache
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

        # Fetch from API
        logger.info(f"Fetching fresh data from {endpoint_path}")
        data = await self.api_client.fetch_with_pagination(endpoint_path, params)

        # Cache the result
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

        # Copy over optional parameters
        optional_params = [
            "competitionIds",
            "conferenceIds",
            "tournamentIds",
            "teamIds",
            "gameIds",
            "teamOrOpponent",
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

        # Handle splits array
        if "splits" in arguments and arguments["splits"]:
            params["splits"] = ",".join(arguments["splits"])

        return params
