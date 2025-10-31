"""Configuration management for the MCP server"""

import json
import os
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv


class Config:
    """Configuration manager for the MCP server"""

    def __init__(self) -> None:
        load_dotenv()

        # API Configuration
        self.api_key = os.getenv("CBB_ANALYTICS_API_KEY")
        if not self.api_key:
            raise ValueError(
                "CBB_ANALYTICS_API_KEY environment variable not set. "
                "Please set it in your .env file or environment."
            )

        self.base_url = "https://rest.cbbanalytics.com/v1"

        # Logging
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        # Load cache TTL configuration
        config_path = Path(__file__).parent.parent.parent / "config.json"
        with open(config_path) as f:
            config_data = json.load(f)
            self.cache_config: Dict[str, Any] = config_data["cache"]

        # Pagination limits
        self.max_page_fetch_limit: int = self.cache_config.get("maxPageFetchLimit", 10000)
        self.api_page_size: int = 1000  # API maximum

    def get_ttl(self, category: str, endpoint: str) -> int:
        """
        Get TTL for a specific endpoint

        Args:
            category: Category of the endpoint (e.g., 'entities', 'stats')
            endpoint: Specific endpoint name

        Returns:
            TTL in milliseconds
        """
        try:
            return self.cache_config["ttl"][category][endpoint]
        except KeyError:
            # Default to 1 hour if not configured
            return 3600000
