"""MCP Server for NCAA Basketball Statistics"""

import asyncio
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from .api_client import CBBAnalyticsClient
from .cache import CacheManager
from .config import Config
from .tools import (
    CacheTools,
    EntitiesTools,
    FieldSearchTool,
    LineupStatsTools,
    PlayerStatsTools,
    PossessionsTools,
    TeamStatsTools,
)


class NCAABasketballMCPServer:
    """MCP Server for NCAA Basketball Statistics"""

    def __init__(self) -> None:
        # Initialize configuration
        self.config = Config()

        # Configure logging
        logging.basicConfig(
            level=getattr(logging, self.config.log_level),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )
        self.logger = logging.getLogger(__name__)

        # Initialize MCP server
        self.server = Server("ncaa-basketball-stats")

        # Initialize core components
        self.cache = CacheManager()
        self.api_client = CBBAnalyticsClient(self.config)

        # Initialize tool handlers
        self.team_stats = TeamStatsTools(self.api_client, self.cache, self.config)
        self.player_stats = PlayerStatsTools(self.api_client, self.cache, self.config)
        self.lineup_stats = LineupStatsTools(self.api_client, self.cache, self.config)
        self.possessions = PossessionsTools(self.api_client, self.cache, self.config)
        self.entities = EntitiesTools(self.api_client, self.cache, self.config)
        self.field_search = FieldSearchTool()
        self.cache_tools = CacheTools(self.cache)

        # Register handlers
        self._register_handlers()

        self.logger.info("NCAA Basketball MCP Server initialized")

    def _register_handlers(self) -> None:
        """Register MCP server handlers"""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List all available tools"""
            return [
                self.team_stats.get_tool_definition(),
                self.player_stats.get_tool_definition(),
                self.lineup_stats.get_tool_definition(),
                self.possessions.get_tool_definition(),
                self.entities.get_tool_definition(),
                self.field_search.get_tool_definition(),
                self.cache_tools.get_tool_definition(),
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
            """Handle tool calls"""
            self.logger.info(f"Tool called: {name}")
            self.logger.debug(f"Arguments: {arguments}")

            try:
                # Route to appropriate tool handler
                if name == "get_team_stats":
                    result = await self.team_stats.execute(arguments)
                elif name == "get_player_stats":
                    result = await self.player_stats.execute(arguments)
                elif name == "get_lineup_stats":
                    result = await self.lineup_stats.execute(arguments)
                elif name == "get_possessions_chances":
                    result = await self.possessions.execute(arguments)
                elif name == "get_entities":
                    result = await self.entities.execute(arguments)
                elif name == "search_field_definitions":
                    result = await self.field_search.execute(arguments)
                elif name == "invalidate_cache":
                    result = await self.cache_tools.execute(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")

                # Convert result to JSON string
                import json

                result_text = json.dumps(result, indent=2)
                return [TextContent(type="text", text=result_text)]

            except Exception as e:
                self.logger.error(f"Error executing tool {name}: {e}", exc_info=True)
                import json

                error_result = {"success": False, "error": str(e), "tool": name}
                return [TextContent(type="text", text=json.dumps(error_result, indent=2))]

    async def run(self) -> None:
        """Run the MCP server"""
        async with stdio_server() as (read_stream, write_stream):
            self.logger.info("Server running on stdio")
            await self.server.run(
                read_stream, write_stream, self.server.create_initialization_options()
            )


async def main() -> None:
    """Main entry point"""
    try:
        server = NCAABasketballMCPServer()
        await server.run()
    except Exception as e:
        logging.error(f"Fatal error: {e}", exc_info=True)
        raise


def run_server() -> None:
    """Synchronous entry point for command line"""
    asyncio.run(main())


if __name__ == "__main__":
    run_server()
