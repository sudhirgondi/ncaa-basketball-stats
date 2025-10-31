# NCAA Basketball Statistics MCP Server

An MCP (Model Context Protocol) server that provides access to NCAA Basketball statistics from the CBB Analytics API. This server enables AI assistants like Claude to query comprehensive basketball data including team stats, player stats, game information, and more.

## Features

- 🏀 **Comprehensive Statistics**: Access team and player statistics at game and aggregated levels
- 📊 **Multiple Data Sources**: Box score data, play-by-play data, and advanced metrics
- 🔄 **Smart Caching**: Configurable in-memory caching with TTL to minimize API calls
- 📈 **Lineup Analysis**: Get lineup combinations and on/off court statistics
- 🎯 **Granular Data**: Access possession and chance level data
- 🔍 **Field Definitions**: Built-in search for field meanings and descriptions
- ⚡ **Auto-pagination**: Automatically fetches all pages of data up to configurable limits

## Available Tools

1. **get_team_stats** - Team statistics (game-level and aggregated)
2. **get_player_stats** - Player statistics (game-level and aggregated)
3. **get_lineup_stats** - Lineup combinations and on/off court analysis
4. **get_possessions_chances** - Possession and chance level data
5. **get_entities** - Reference data (teams, players, competitions, conferences, games)
6. **search_field_definitions** - Search and understand API field definitions
7. **invalidate_cache** - Manage cached data

## Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) - Fast Python package installer
- CBB Analytics API key (email nick@cbbanalytics.com with your use case to request)

## Installation

### Installing uv

If you don't have `uv` installed:

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Local Installation

1. **Clone or download this repository**

```bash
cd /path/to/ncaa-basketball-stats
```

2. **Create a virtual environment and install dependencies**

```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

3. **Set up your API key**

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

```env
CBB_ANALYTICS_API_KEY=your_actual_api_key_here
LOG_LEVEL=INFO
```

4. **Verify installation**

```bash
# Run tests
uv pip install -e ".[dev]"
pytest

# Test the server (should show help)
python -m ncaa_mcp_server.server --help
```

### Remote Installation (from Git)

You can install directly from a Git repository:

```bash
# Install from GitHub
uv pip install git+https://github.com/yourusername/ncaa-basketball-stats.git

# Or from a specific branch
uv pip install git+https://github.com/yourusername/ncaa-basketball-stats.git@main
```

## Configuration

### Cache TTL Settings

Edit `config.json` to customize cache durations (in milliseconds):

```json
{
  "cache": {
    "ttl": {
      "entities": {
        "competitions": 86400000,  // 24 hours
        "teams": 86400000,
        "players": 86400000
      },
      "stats": {
        "game-box": 3600000,       // 1 hour
        "agg-box": 3600000
      },
      "possessions": {
        "possessions": 300000      // 5 minutes
      }
    },
    "maxPageFetchLimit": 10000    // Maximum records to fetch
  }
}
```

### Environment Variables

- `CBB_ANALYTICS_API_KEY` (required): Your CBB Analytics API key
- `LOG_LEVEL` (optional): Logging level - DEBUG, INFO, WARNING, ERROR (default: INFO)

## Configuring with Claude Desktop

To use this MCP server with Claude Desktop:

### Method 1: Local Installation

1. **Install the server locally** (see Installation section above)

2. **Edit Claude Desktop configuration**

On macOS:
```bash
code ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

On Windows:
```bash
code %APPDATA%\Claude\claude_desktop_config.json
```

3. **Add the server configuration**

```json
{
  "mcpServers": {
    "ncaa-basketball-stats": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/ncaa-basketball-stats",
        "run",
        "ncaa-mcp-server"
      ],
      "env": {
        "CBB_ANALYTICS_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

**Important**: Replace `/absolute/path/to/ncaa-basketball-stats` with the actual path to your installation.

### Method 2: Remote Installation (from Git)

If you've pushed this to a Git repository:

```json
{
  "mcpServers": {
    "ncaa-basketball-stats": {
      "command": "uvx",
      "args": [
        "ncaa-basketball-stats-mcp@git+https://github.com/yourusername/ncaa-basketball-stats.git"
      ],
      "env": {
        "CBB_ANALYTICS_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

### Method 3: Using Python directly

If you prefer using Python directly:

```json
{
  "mcpServers": {
    "ncaa-basketball-stats": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": [
        "-m",
        "ncaa_mcp_server.server"
      ],
      "env": {
        "CBB_ANALYTICS_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

4. **Restart Claude Desktop**

After saving the configuration, completely quit and restart Claude Desktop.

5. **Verify the connection**

In Claude Desktop, look for the 🔌 icon indicating MCP servers are connected. You can ask Claude:

> "What MCP tools do you have access to?"

Claude should list the NCAA Basketball statistics tools.

## Usage Examples

### Example 1: Get Current Season Competition ID

```
Can you find the competition ID for the current Men's Basketball season?
```

Claude will use `get_entities` with endpoint='competitions' to find the latest season.

### Example 2: Get Team Season Statistics

```
Get the season statistics for Duke (team ID 150) in the 2024-2025 season (competition ID 38409)
```

Claude will use `get_team_stats` with:
- endpoint: 'agg-box'
- competitionIds: '38409'
- teamIds: '150'
- splits: ['season']

### Example 3: Compare Two Players

```
Compare the stats for players 12345 and 67890 in competition 38409
```

Claude will use `get_player_stats` to fetch and compare the statistics.

### Example 4: Search Field Definitions

```
What does the field 'offRtg' mean in the API responses?
```

Claude will use `search_field_definitions` to look up the field definition.

### Example 5: Get Game Results

```
Get all games for competition 38409 played on 2024-12-15
```

Claude will use `get_entities` with endpoint='games' and appropriate filters.

## API Endpoints Reference

### Team Stats
- `period-box`: Stats by period (half/quarter)
- `game-box`: Game stats from box score
- `game-pbp`: Game stats from play-by-play
- `agg-box`: Aggregated stats from box score
- `agg-pbp`: Aggregated stats from play-by-play
- `agg-by-qualifier`: Stats by possession/chance qualifiers

### Player Stats
- `game-box`: Game stats from box score
- `game-pbp`: Game stats from play-by-play
- `agg-box`: Aggregated stats from box score
- `agg-pbp`: Aggregated stats from play-by-play

### Lineup Stats
- `lineups-agg`: Lineup combination statistics
- `on-off-agg`: Player on/off court statistics

### Possessions & Chances
- `possessions`: Possession-level data
- `chances`: Chance-level data

### Entities
- `competitions`: Season/gender combinations
- `conferences`: Conference information
- `games`: Game details and schedules
- `tournaments`: Tournament information
- `teams`: Team information
- `competition-teams`: Team-season pairs
- `players`: Player information
- `competition-team-players`: Player-team-season triplets

## Common Parameters

- `competitionIds`: Required for most endpoints. Use `get_entities` with endpoint='competitions' to find IDs
- `teamIds`: Filter by specific teams
- `playerIds`: Filter by specific players
- `gameIds`: Filter by specific games
- `splits`: For aggregated data - ['l5g', 'l10g', 'season', 'confReg']
- `location`: Filter by game location - 'home', 'away', 'neutral'
- `teamOrOpponent`: 'team', 'opponent', or 'all'

## Troubleshooting

### Server not appearing in Claude Desktop

1. Check the configuration file path is correct
2. Verify the JSON syntax is valid (use a JSON validator)
3. Check that the path to the project is absolute, not relative
4. Ensure the API key is set correctly
5. Check Claude Desktop logs:
   - macOS: `~/Library/Logs/Claude/`
   - Windows: `%APPDATA%\Claude\logs\`

### Authentication Errors

- Verify your API key is correct in `.env` or the Claude config
- Contact nick@cbbanalytics.com to verify your API key is active

### Cache Issues

Use the `invalidate_cache` tool to clear cached data:
- Clear all: `{"get_stats": false}`
- Clear specific pattern: `{"pattern": "stats/team"}`
- Get cache stats: `{"get_stats": true}`

### Rate Limiting

If you receive 429 errors:
- Wait a few minutes before retrying
- Consider increasing cache TTLs in `config.json`
- Contact CBB Analytics about your rate limits

## Development

### Running Tests

```bash
# Install development dependencies
uv pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov=ncaa_mcp_server --cov-report=html

# Run specific test file
pytest tests/test_cache.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type checking
mypy src/
```

## Data Coverage

CBB Analytics data goes back to the 2018-2019 season. The API provides:
- Men's and Women's basketball
- Division I, II, and III
- Regular season and tournament games
- Box score and play-by-play derived statistics

## License

This project is provided as-is for use with the CBB Analytics API. Please refer to the CBB Analytics terms of service for data usage restrictions.

## Support

- **MCP Server Issues**: Create an issue in this repository
- **API Questions**: Email nick@cbbanalytics.com
- **API Documentation**: https://rest.cbbanalytics.com/api-docs/

## Acknowledgments

- Data provided by [CBB Analytics](https://cbbanalytics.com)
- Built with the [Model Context Protocol](https://modelcontextprotocol.io)
- Powered by [Genius Sports](https://www.geniussports.com/) NCAA Basketball data
