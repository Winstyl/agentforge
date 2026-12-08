import pytest
from agentforge.tools.registry import registry

@registry.register("get_weather", "Returns the weather for a city")
def get_weather(city: str) -> str:
    if city.lower() == "london":
        return "Rainy"
    return "Sunny"

def test_weather_tool():
    assert registry.execute("get_weather", {"city": "London"}) == "Rainy"
    assert registry.execute("get_weather", {"city": "Dubai"}) == "Sunny"
