"""Client for CBB Analytics REST API"""

import logging
from typing import Any, Dict, List, Optional

import httpx

from .config import Config
from .utils.error_handler import handle_api_error

logger = logging.getLogger(__name__)


class CBBAnalyticsClient:
    """Client for CBB Analytics REST API"""

    def __init__(self, config: Config) -> None:
        self.config = config
        self.base_url = config.base_url
        self.headers = {"x-api-key": config.api_key, "Accept": "application/json"}

    async def fetch_with_pagination(
        self, endpoint: str, params: Dict[str, Any], max_records: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch data with automatic pagination

        Args:
            endpoint: API endpoint path (e.g., 'stats/team/game-box')
            params: Query parameters
            max_records: Maximum records to fetch (defaults to config limit)

        Returns:
            List of all records fetched across all pages
        """
        max_records = max_records or self.config.max_page_fetch_limit
        all_results: List[Dict[str, Any]] = []
        offset = 0

        logger.info(f"Fetching from {endpoint} with pagination (max: {max_records})")

        async with httpx.AsyncClient(timeout=30.0) as client:
            while len(all_results) < max_records:
                # Update pagination params
                current_params = {
                    **params,
                    "limit": min(self.config.api_page_size, max_records - len(all_results)),
                    "offset": offset,
                }

                logger.debug(f"Fetching page: offset={offset}, limit={current_params['limit']}")

                try:
                    response = await client.get(
                        f"{self.base_url}/{endpoint}", headers=self.headers, params=current_params
                    )

                    # Handle errors
                    if response.status_code != 200:
                        handle_api_error(response)

                    results = response.json()

                    if not results:
                        logger.debug("No more results, stopping pagination")
                        break

                    all_results.extend(results)
                    logger.debug(f"Fetched {len(results)} records (total: {len(all_results)})")

                    # Stop if we got fewer results than requested (last page)
                    if len(results) < current_params["limit"]:
                        logger.debug("Received partial page, stopping pagination")
                        break

                    offset += len(results)

                except Exception as e:
                    logger.error(f"Error fetching page at offset {offset}: {e}")
                    raise

        logger.info(f"Completed pagination: {len(all_results)} total records")
        return all_results
