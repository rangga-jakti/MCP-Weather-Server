"""Browser demo page for the MCP Weather Server.

The page uses clearly labeled simulated data so anyone can see the
shape of the tool responses without an OpenWeather API key. It does
not call the live API.

Run it with:  mcp-weather-demo [--host 127.0.0.1] [--port 8080]
"""

import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# Simulated sample data, shaped like get_current_weather responses.
SAMPLE_CITIES = [
    {
        "city": "Jakarta",
        "country": "ID",
        "temperature": 31.5,
        "feels_like": 36.2,
        "humidity": 85,
        "wind_speed": 4.2,
        "condition": "Rain",
        "description": "heavy intensity rain",
        "aqi_label": "Moderate",
    },
    {
        "city": "London",
        "country": "GB",
        "temperature": 12.0,
        "feels_like": 10.4,
        "humidity": 71,
        "wind_speed": 6.1,
        "condition": "Clouds",
        "description": "overcast clouds",
        "aqi_label": "Good",
    },
    {
        "city": "Tokyo",
        "country": "JP",
        "temperature": 21.3,
        "feels_like": 21.0,
        "humidity": 58,
        "wind_speed": 3.4,
        "condition": "Clear",
        "description": "clear sky",
        "aqi_label": "Fair",
    },
]

TOOLS = [
    "get_current_weather(city)",
    "get_forecast(city, days)",
    "get_weather_by_coords(lat, lon)",
    "get_air_quality(city)",
    "get_cache_stats()",
]


def render_demo_html() -> str:
    cards = "\n".join(
        f"""<article class="card">
  <h2>{c["city"]}, {c["country"]}</h2>
  <p class="temp">{c["temperature"]:.1f}°C</p>
  <p>{c["description"]}</p>
  <ul>
    <li>Feels like {c["feels_like"]:.1f}°C</li>
    <li>Humidity {c["humidity"]}%</li>
    <li>Wind {c["wind_speed"]} m/s</li>
    <li>Air quality: {c["aqi_label"]}</li>
  </ul>
</article>"""
        for c in SAMPLE_CITIES
    )
    tools = "\n".join(f"<li><code>{tool}</code></li>" for tool in TOOLS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>MCP Weather Server demo</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 960px;
         padding: 0 1rem; background: #0b1220; color: #e6edf3; }}
  .badge {{ display: inline-block; background: #b45309; color: #fff; border-radius: 6px;
            padding: 0.2rem 0.6rem; font-weight: 600; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; }}
  .card {{ background: #111a2e; border: 1px solid #1f2c47; border-radius: 12px; padding: 1rem; }}
  .temp {{ font-size: 2.4rem; margin: 0.4rem 0; }}
  code {{ background: #1f2c47; padding: 0.1rem 0.35rem; border-radius: 4px; }}
</style>
</head>
<body>
<h1>MCP Weather Server</h1>
<p><span class="badge">DEMO</span> Simulated sample data for illustration.
This page does not call the live OpenWeather API and needs no API key.</p>
<section class="grid">
{cards}
</section>
<h2>MCP tools</h2>
<ul>
{tools}
</ul>
<p>Run the real server over stdio with <code>mcp-weather</code>, or over
streamable HTTP with <code>mcp-weather --transport http --port 8000</code>.</p>
</body>
</html>
"""


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 (stdlib handler name)
        if self.path == "/api/sample":
            body = json.dumps({"demo": True, "simulated": True, "cities": SAMPLE_CITIES}).encode()
            content_type = "application/json"
        else:
            body = render_demo_html().encode()
            content_type = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # keep demo output quiet
        pass


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="MCP Weather Server demo page (simulated data)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args(argv)
    server = HTTPServer((args.host, args.port), DemoHandler)
    print(f"Demo page (simulated data) at http://{args.host}:{args.port}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
