from langchain.tools import tool
import requests
import os
from dotenv import load_dotenv

load_dotenv()

@tool
def get_weather(city: str, days: int = 0) -> str:
    """Get the weather for a city using Gaode Map API.

    Args:
        city: The name of the city to get weather for
        days: Number of days to forecast (0 for current weather, up to 4 for future forecast)
    """

    # API获取

    api_key = os.getenv("AMAP_API_KEY")
    if not api_key:
        return "Error: AMAP_API_KEY not set in .env file"
    
    # First, get location coordinates using geocoding API
    geo_url = "https://restapi.amap.com/v3/geocode/geo"
    geo_params = {
        "key": api_key,
        "address": city,
        "output": "json"
    }
    
    try:
        geo_response = requests.get(geo_url, params=geo_params)
        geo_response.raise_for_status()
        geo_data = geo_response.json()
        
        if geo_data["status"] != "1" or not geo_data["geocodes"]:
            return f"Error: Could not find location for {city}"
        
        # Get location coordinates
        location = geo_data["geocodes"][0]["location"]
        longitude, latitude = location.split(",")
        
        # Then get weather information using weather API
        weather_url = "https://restapi.amap.com/v3/weather/weatherInfo"
        weather_params = {
            "key": api_key,
            "city": geo_data["geocodes"][0]["adcode"],
            "extensions": "all" if days > 0 else "base",
            "output": "json"
        }
        
        weather_response = requests.get(weather_url, params=weather_params)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
        
        if days == 0:
            # Current weather
            if weather_data["status"] != "1" or not weather_data["lives"]:
                return f"Error: Could not get weather for {city}"
            
            # Extract weather information
            live = weather_data["lives"][0]
            weather = live["weather"]
            temp = live["temperature"]
            humidity = live["humidity"]
            wind_direction = live["winddirection"]
            wind_power = live["windpower"]
            
            return f"{city}的当前天气：{weather}，温度：{temp}°C，湿度：{humidity}%，风向：{wind_direction}，风力：{wind_power}级"
        else:
            # Future weather forecast
            if weather_data["status"] != "1" or not weather_data["forecasts"]:
                return f"Error: Could not get weather forecast for {city}"
            
            forecast = weather_data["forecasts"][0]
            city_name = forecast["city"]
            forecast_days = forecast["casts"]
            
            # Limit to requested days, max 4
            days = min(days, 4)
            forecast_days = forecast_days[:days]
            
            result = f"{city_name}的未来{days}天天气预报：\n"
            for day in forecast_days:
                date = day["date"]
                day_weather = day["dayweather"]
                night_weather = day["nightweather"]
                day_temp = day["daytemp"]
                night_temp = day["nighttemp"]
                day_wind = day["daywind"]
                night_wind = day["nightwind"]
                day_power = day["daypower"]
                night_power = day["nightpower"]
                
                result += f"{date}：白天{day_weather}，夜间{night_weather}，温度：{night_temp}°C~{day_temp}°C，白天风向：{day_wind}，风力：{day_power}级，夜间风向：{night_wind}，风力：{night_power}级\n"
            
            return result
    except Exception as e:
        return f"Error getting weather: {str(e)}"
