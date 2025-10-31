"""Lineup and on/off statistics tool"""

import logging
from typing import Any, Dict

from mcp.types import Tool

logger = logging.getLogger(__name__)


class LineupStatsTools:
    """Lineup and on/off statistics tool handler"""

    ENDPOINTS = {
        "lineups-agg": "stats/lineups/agg",
        "on-off-agg": "stats/on-off/agg",
    }

    def __init__(self, api_client: Any, cache: Any, config: Any) -> None:
        self.api_client = api_client
        self.cache = cache
        self.config = config

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="get_lineup_stats",
            description="""
Get NCAA basketball lineup and on/off court statistics from CBB Analytics API.

Available endpoints:
- lineups-agg: Lineup aggregated statistics (stats for specific player combinations)
- on-off-agg: Player on/off/diff statistics (team performance with/without player)

For on-off-agg endpoint:
- Use onOffDiff parameter to control which stats to return:
  * on: Stats when player is on court
  * off: Stats when player is off court
  * diff: Difference between on and off
  * all: All three stat types

Common fields returned:
- pts: Points scored
- offRtg/defRtg: Offensive/Defensive rating
- poss: Possessions
- eFGPct: Effective field goal percentage
- tovPct: Turnover percentage
- orbPct: Offensive rebounding percentage
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {
                        "type": "string",
                        "enum": list(self.ENDPOINTS.keys()),
                        "description": "Which lineup stats endpoint to query",
                    },
                    "competitionIds": {
                        "type": "string",
                        "description": "REQUIRED. Comma-separated competition IDs",
                    },
                    "conferenceIds": {"type": "string", "description": "Comma-separated conference IDs"},
                    "teamIds": {"type": "string", "description": "Comma-separated team IDs"},
                    "playerIds": {
                        "type": "string",
                        "description": "Comma-separated player IDs (for on-off endpoint)",
                    },
                    "teamOrOpponent": {
                        "type": "string",
                        "enum": ["all", "team", "opponent"],
                        "description": "Return team stats, opponent stats, or both",
                    },
                    "onOffDiff": {
                        "type": "string",
                        "enum": ["all", "on", "off", "diff"],
                        "description": "For on-off endpoint: which stats to return",
                    },
                    "splits": {
                        "type": "array",
                        "items": {"type": "string", "enum": ["l5g", "l10g", "season", "confReg"]},
                        "description": "Statistical splits",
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

        ttl = self.config.get_ttl("lineup", endpoint_key)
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
            "playerIds",
            "teamOrOpponent",
            "onOffDiff",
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
