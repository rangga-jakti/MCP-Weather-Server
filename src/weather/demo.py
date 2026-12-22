"""Browser demo page for the MCP Weather Server.

The page uses clearly labeled simulated data so anyone can see the
shape of the tool responses without an OpenWeather API key. It does
not call the live API. Pick a city from the selector to preview the
simulated response for that city.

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
    {
        "city": "Singapore", "country": "SG", "temperature": 30.1, "feels_like": 35.0,
        "humidity": 82, "wind_speed": 3.1, "condition": "Clouds",
        "description": "scattered clouds", "aqi_label": "Good",
    },
    {
        "city": "Sydney", "country": "AU", "temperature": 24.6, "feels_like": 24.1,
        "humidity": 49, "wind_speed": 5.8, "condition": "Clear",
        "description": "clear sky", "aqi_label": "Good",
    },
    {
        "city": "Dubai", "country": "AE", "temperature": 38.4, "feels_like": 41.2,
        "humidity": 31, "wind_speed": 4.9, "condition": "Clear",
        "description": "sunny and hot", "aqi_label": "Moderate",
    },
    {
        "city": "New York", "country": "US", "temperature": 18.7, "feels_like": 18.2,
        "humidity": 54, "wind_speed": 5.2, "condition": "Clouds",
        "description": "broken clouds", "aqi_label": "Good",
    },
    {
        "city": "Reykjavik", "country": "IS", "temperature": 4.3, "feels_like": 0.8,
        "humidity": 76, "wind_speed": 9.4, "condition": "Wind",
        "description": "cold wind, light drizzle", "aqi_label": "Good",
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
    options = "\n".join(
        f'<option value="{i}">{c["city"]}, {c["country"]}</option>'
        for i, c in enumerate(SAMPLE_CITIES)
    )
    tools = "\n".join(f"<li><code>{tool}</code></li>" for tool in TOOLS)
    data = json.dumps(SAMPLE_CITIES)
    first = SAMPLE_CITIES[0]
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
  .card {{ background: #111a2e; border: 1px solid #1f2c47; border-radius: 12px;
           padding: 1.5rem; max-width: 420px; margin-top: 1rem; }}
  .temp {{ font-size: 3rem; margin: 0.4rem 0; }}
  label {{ display: block; margin: 1.2rem 0 0.4rem; font-weight: 600; }}
  select {{ font-size: 1.05rem; padding: 0.55rem 0.8rem; border-radius: 8px;
            background: #111a2e; color: #e6edf3; border: 1px solid #2b3d63; }}
  code {{ background: #1f2c47; padding: 0.1rem 0.35rem; border-radius: 4px; }}
</style>
</head>
<body>
<h1>MCP Weather Server</h1>
<p><span class="badge">DEMO</span> Simulated sample data for illustration.
This page does not call the live OpenWeather API and needs no API key.</p>
<label for="city-picker">Pick a city (simulated data)</label>
<select id="city-picker" aria-label="Pick a city">
{options}
</select>
<section class="card">
  <h2 id="city-name">{first["city"]}, {first["country"]}</h2>
  <p class="temp" id="city-temp">{first["temperature"]:.1f}\u00b0C</p>
  <p id="city-desc">{first["description"]}</p>
  <ul>
    <li>Feels like <span id="city-feels">{first["feels_like"]:.1f}\u00b0C</span></li>
    <li>Humidity <span id="city-humidity">{first["humidity"]}%</span></li>
    <li>Wind <span id="city-wind">{first["wind_speed"]} m/s</span></li>
    <li>Air quality: <span id="city-aqi">{first["aqi_label"]}</span></li>
  </ul>
  <p><small>Simulated response, shaped like <code>get_current_weather(city)</code>.</small></p>
</section>
<h2>MCP tools</h2>
<ul>
{tools}
</ul>
<p>Run the real server over stdio with <code>mcp-weather</code>, or over
streamable HTTP with <code>mcp-weather --transport http --port 8000</code>.
The real tools accept any city name, not only the demo list above.</p>
<script>
const CITIES = {data};
const picker = document.getElementById("city-picker");
function show(i) {{
  const c = CITIES[i];
  document.getElementById("city-name").textContent = c.city + ", " + c.country;
  document.getElementById("city-temp").textContent = c.temperature.toFixed(1) + "\u00b0C";
  document.getElementById("city-desc").textContent = c.description;
  document.getElementById("city-feels").textContent = c.feels_like.toFixed(1) + "\u00b0C";
  document.getElementById("city-humidity").textContent = c.humidity + "%";
  document.getElementById("city-wind").textContent = c.wind_speed + " m/s";
  document.getElementById("city-aqi").textContent = c.aqi_label;
}}
picker.addEventListener("change", () => show(Number(picker.value)));
</script>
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
