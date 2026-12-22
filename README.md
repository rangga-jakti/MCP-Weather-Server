# MCP Weather Server

A Model Context Protocol (MCP) server that provides weather data via the OpenWeather API. Built with FastMCP, tested with 41 pytest tests, and containerized with Docker.

## Demo

### Browser demo (simulated data)
![Browser demo with simulated data](docs/demo.png)

Run it locally with `mcp-weather-demo`, then open http://127.0.0.1:8080/. The page uses simulated sample data, it does not call the live API. Pick a city from the selector (Jakarta, Singapore, Tokyo, Sydney, Dubai, London, New York, Reykjavik) to preview each simulated response. The real tools accept any city name.

### get_current_weather
![get_current_weather](assets/demo-current-weather.png)

### get_forecast
![get_forecast](assets/demo-forecast.png)

### get_weather_by_coords
![get_weather_by_coords](assets/demo-coords.png)

## Features

- `get_current_weather(city)`, current weather by city name
- `get_forecast(city, days)`, 3-hour interval forecast up to 5 days
- `get_weather_by_coords(lat, lon)`, weather by geographic coordinates
- `get_air_quality(city)`, AQI and pollutant levels by city name
- `get_cache_stats()`, response cache statistics
- Streamable HTTP transport for remote MCP clients, stdio by default
- In-memory TTL response cache (10 minutes by default) to save API quota
- Browser demo page with clearly labeled simulated data, no API key needed
- 41 pytest tests with mocked HTTP responses
- Multi-stage Docker build
- GitHub Actions CI

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/rangga-jakti/MCP-Weather-Server
cd MCP-Weather-Server

cp .env.example .env
# Edit .env → add your OPENWEATHER_API_KEY

make install
```

### 2. Run

```bash
make run
```

### 3. Run with Docker

```bash
make docker-build
make docker-run
```

## Transports and cache

Stdio (default, for local MCP clients):

```bash
mcp-weather
```

Streamable HTTP (for remote MCP clients):

```bash
mcp-weather --transport http --host 127.0.0.1 --port 8000
# MCP endpoint: http://127.0.0.1:8000/mcp
```

Transport, host, and port can also be set with `MCP_TRANSPORT`, `MCP_HOST`, and `MCP_PORT`.

Identical lookups are cached in memory for `CACHE_TTL_SECONDS` (default 600, set 0 to disable), up to `CACHE_MAX_ENTRIES` entries (default 256). Check hit and miss counts with the `get_cache_stats` tool.

## Testing

```bash
make test        # Run all tests with coverage
make test-v      # Verbose output
```

Coverage report saved to `htmlcov/index.html`.

## Integrate with Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "weather": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "--env-file", ".env", "mcp-weather-server"]
    }
  }
}
```

Then ask Claude: *"Cuaca Jakarta sekarang gimana?"*

## API Key

Get a free OpenWeather API key at [openweathermap.org](https://openweathermap.org/api).

## Tools Reference

| Tool | Parameters | Description |
|------|-----------|-------------|
| `get_current_weather` | `city: str` | Current weather by city |
| `get_forecast` | `city: str`, `days: int (1-5)` | Multi-day forecast |
| `get_weather_by_coords` | `lat: float`, `lon: float` | Weather by coordinates |
| `get_air_quality` | `city: str` | AQI & pollutant levels (CO, NO2, O3, PM2.5, dll) |

## Project Structure

```
mcp-weather-server/
├── src/weather/
│   ├── __init__.py
│   ├── client.py       # OpenWeather API client
│   ├── config.py       # Pydantic settings
│   ├── exceptions.py   # Custom exceptions
│   ├── models.py       # Pydantic models
│   └── server.py       # FastMCP server & tools
├── tests/
│   ├── conftest.py
│   ├── test_client.py
│   ├── test_tools.py
│   └── test_exceptions.py
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── pyproject.toml
```

## License

MIT. See [LICENSE](LICENSE).
