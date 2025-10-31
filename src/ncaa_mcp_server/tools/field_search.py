"""Field definitions search tool"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List

from mcp.types import Tool

logger = logging.getLogger(__name__)


class FieldSearchTool:
    """Tool to search field definitions from CSV"""

    def __init__(self) -> None:
        self.csv_path = Path(__file__).parent.parent / "data" / "CBB API Field Definitions.csv"
        self._load_definitions()

    def _load_definitions(self) -> None:
        """Load field definitions from CSV file"""
        self.definitions: List[Dict[str, str]] = []
        try:
            with open(self.csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                self.definitions = list(reader)
            logger.info(f"Loaded {len(self.definitions)} field definitions")
        except FileNotFoundError:
            logger.warning(f"Field definitions CSV not found at {self.csv_path}")
            self.definitions = []

    def get_tool_definition(self) -> Tool:
        """Get MCP tool definition"""
        return Tool(
            name="search_field_definitions",
            description="""
Search field definitions for NCAA Basketball API responses.

Use this tool to understand what fields mean in the API responses. You can search by:
- Field key (exact match)
- Field label or description (partial match)

Examples:
- Search for 'pts' to find point-related fields
- Search for 'rebound' to find all rebounding statistics
- Search for 'offensive rating' to find efficiency metrics

Each field definition includes:
- key: The field name in API responses
- label: Short display label
- description: Full description of what the field represents
- unit: Unit of measurement (int, pct, num, ratio)
- sign: Whether higher is better (pos) or worse (neg)
            """.strip(),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (field key, label, or description)",
                    },
                    "exact_match": {
                        "type": "boolean",
                        "description": "If true, only match exact field key. If false, search in all fields (default: false)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return (default: 20)",
                    },
                },
                "required": ["query"],
            },
        )

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool"""
        query = arguments["query"].lower()
        exact_match = arguments.get("exact_match", False)
        limit = arguments.get("limit", 20)

        if not self.definitions:
            return {
                "success": False,
                "error": "Field definitions not loaded. CSV file may be missing.",
                "data": [],
            }

        if exact_match:
            # Exact match on key field
            results = [d for d in self.definitions if d.get("key", "").lower() == query]
        else:
            # Partial match on any field
            results = [
                d
                for d in self.definitions
                if query in d.get("key", "").lower()
                or query in d.get("label1", "").lower()
                or query in d.get("label2", "").lower()
                or query in d.get("label3", "").lower()
                or query in d.get("label4", "").lower()
                or query in d.get("description", "").lower()
            ]

        # Limit results
        results = results[:limit]

        logger.info(f"Field search for '{query}': {len(results)} results")

        return {
            "success": True,
            "data": results,
            "metadata": {
                "query": arguments["query"],
                "exact_match": exact_match,
                "resultCount": len(results),
                "totalDefinitions": len(self.definitions),
            },
        }
