"""Cache management tool"""

import logging
from typing import Any, Dict

from mcp.types import Tool

logger = logging.getLogger(__name__)


class CacheTools:
    """Cache management tool handler"""

    def __init__(self, cache: Any) -> None:
        self.cache = cache

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="invalidate_cache",
            description="""
Invalidate (clear) cached data in the MCP server.

Use this tool to:
- Clear all cached data
- Clear cache for specific endpoints
- Force fresh data retrieval on next request

Operations:
- Clear all: Don't provide pattern parameter
- Clear specific: Provide pattern to match cache keys (e.g., 'stats/team' to clear all team stats)

Cache statistics are also returned showing what was cleared.
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "Optional pattern to match cache keys. If not provided, clears all cache.",
                    },
                    "get_stats": {
                        "type": "boolean",
                        "description": "If true, return cache statistics instead of clearing (default: false)",
                    },
                },
            },
        )

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool"""
        get_stats = arguments.get("get_stats", False)

        if get_stats:
            # Return cache statistics
            stats = self.cache.get_stats()
            logger.info("Retrieved cache statistics")
            return {
                "success": True,
                "operation": "get_stats",
                "stats": stats,
            }
        else:
            # Invalidate cache
            pattern = arguments.get("pattern")
            count = self.cache.invalidate(pattern)

            if pattern:
                message = f"Invalidated {count} cache entries matching pattern '{pattern}'"
            else:
                message = f"Cleared all cache ({count} entries)"

            logger.info(message)

            return {
                "success": True,
                "operation": "invalidate",
                "message": message,
                "entriesCleared": count,
                "pattern": pattern,
            }
