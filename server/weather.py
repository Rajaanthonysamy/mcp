from typing import Any 
import httpx 
from mcp.server.fastmcp import FastMCP 

mcp = FastMCP("weather")

NWS_API_BASE_URL = "https://api.weather.gov"
USER_AGENT = "weather/0.1.0"

async def make_nws_request(url: str)-> dict[str, Any] | None:
    """Make a request to the NWS API with proper error handling"""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json",
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            return None

def format_alert(feature: dict)->str:
    """Format a weather alert feature into a  readable string"""
    props = feature["properties"]
    return f"""
    Event: {props.get("event", "Unknown")}
    Area: {props.get("areaDesc", "Unknown")}
    Severity: {props.get("severity", "Unknown")}
    Description: {props.get("description", "Unknown")}
    Instructions: {props.get("instruction", "Unknown")}
    """

@mcp.tool()
async def get_weather_alerts(state_code: str)-> str:
    """Get weather alerts for a given location
    
    Args: Two letter state code of US states (e.g. "CA", "New York")
    """
    url = f"{NWS_API_BASE_URL}/alerts/active/area/{state_code}"
    data = await make_nws_request(url)
    if not data["features"]:
        return "No weather alerts found"
    alerts = data["features"]
    return "\n".join([format_alert(alert) for alert in alerts])



@mcp.resource("config://app")
async def get_app_config()-> str:
    "Static configuration data"
    return """App configuration here"""

if __name__ == "__main__":
    import asyncio
    import sys
    # Test the weather alerts function
    async def test():
        state = sys.argv[1] if len(sys.argv) > 1 else "NY"
        result = await get_weather_alerts(state)
        print(result)
    asyncio.run(test())