
from pydantic import BaseModel, Field

from backend.app.tools.base import BaseTool


class WeatherArgs(BaseModel):
    city: str = Field(
        description="Name of the city for which weather is requested",
        min_length=2,
        max_length=100,
    )


class WeatherTool(BaseTool):
    name: str = "weather"
    description: str = (
        "Retrieve current weather information for a given city. "
        "Use this tool when the user asks about weather, "
        "temperature, humidity, or weather conditions."
    )
    args_schema: type[BaseModel] = WeatherArgs

    # Mock weather dataset
    WEATHER_DATA = {
        "delhi": {
            "temperature_celsius": 29,
            "condition": "Sunny",
            "humidity": 45,
            "wind_speed_kmh": 12,
        },
        "mumbai": {
            "temperature_celsius": 31,
            "condition": "Cloudy",
            "humidity": 78,
            "wind_speed_kmh": 18,
        },
        "bangalore": {
            "temperature_celsius": 24,
            "condition": "Rainy",
            "humidity": 82,
            "wind_speed_kmh": 10,
        },
        "chennai": {
            "temperature_celsius": 33,
            "condition": "Partly cloudy",
            "humidity": 68,
            "wind_speed_kmh": 16,
        },
    }

    def execute(self, arguments: WeatherArgs) -> dict:
        city = arguments.city.strip().lower()

        weather = self.WEATHER_DATA.get(city)

        if weather is None:
            raise ValueError(
                f"Weather data is not available for {arguments.city}"
            )

        return {
            "city": arguments.city.strip().title(),
            **weather,
        }
