from langchain.tools import tool
import requests
import os
from dotenv import load_dotenv

load_dotenv()

@tool
def get_route_duration(origin: str, destination: str, mode: str = "driving", origin_city: str = "广州", destination_city: str = "广州") -> str:
    """Get the travel duration from origin to destination using Gaode Map API.

    Args:
        origin: The starting location (city name or address)
        destination: The ending location (city name or address)
        mode: Travel mode, can be one of: driving, walking, cycling, bus, electric_car
        origin_city: Optional city name for origin to improve accuracy
        destination_city: Optional city name for destination to improve accuracy
    """

    api_key = os.getenv("AMAP_API_KEY")
    if not api_key:
        return "Error: AMAP_API_KEY not set in .env file"
    
    # First, get location coordinates for origin and destination using geocoding API
    def get_coordinates(address, city=""):
        geo_url = "https://restapi.amap.com/v3/geocode/geo"
        geo_params = {
            "key": api_key,
            "address": address,
            "city": city,
            "output": "json"
        }
        
        try:
            geo_response = requests.get(geo_url, params=geo_params)
            geo_response.raise_for_status()
            geo_data = geo_response.json()
            
            if geo_data["status"] != "1" or not geo_data["geocodes"]:
                return None, None
            
            # Get location coordinates and formatted address
            location = geo_data["geocodes"][0]["location"]
            formatted_address = geo_data["geocodes"][0].get("formatted_address", address)
            return location, formatted_address
        except Exception as e:
            return None, None
    
    # Try to get coordinates with city parameter first
    origin_location, origin_formatted = get_coordinates(origin, origin_city)
    destination_location, destination_formatted = get_coordinates(destination, destination_city)
    
    # If not found, try without city parameter
    if not origin_location:
        origin_location, origin_formatted = get_coordinates(origin)
    if not destination_location:
        destination_location, destination_formatted = get_coordinates(destination)
    
    if not origin_location or not destination_location:
        return "Error: Could not find location for origin or destination"
    
    # Map mode to API parameters
    mode_map = {
        "driving": "driving",
        "walking": "walking",
        "cycling": "bicycling",
        "bus": "transit",
        "electric_car": "electric_car"
    }
    
    if mode not in mode_map:
        return "Error: Invalid mode. Please use one of: driving, walking, cycling, bus, electric_car"
    
    api_mode = mode_map[mode]
    
    # Use appropriate API based on mode
    if api_mode == "transit":
        # Use transit API for bus
        route_url = "https://restapi.amap.com/v3/direction/transit/integrated"
        route_params = {
            "key": api_key,
            "origin": origin_location,
            "destination": destination_location,
            "output": "json"
        }
    elif api_mode == "bicycling":
        # Use cycling API
        route_url = "https://restapi.amap.com/v4/direction/bicycling"
        route_params = {
            "key": api_key,
            "origin": origin_location,
            "destination": destination_location,
            "output": "json"
        }
    else:
        # Use driving API for driving and electric car
        route_url = "https://restapi.amap.com/v3/direction/driving"
        route_params = {
            "key": api_key,
            "origin": origin_location,
            "destination": destination_location,
            "output": "json"
        }
        
        # For electric car, add extension parameter
        if api_mode == "electric_car":
            route_params["extensions"] = "all"
    
    try:
        route_response = requests.get(route_url, params=route_params)
        route_response.raise_for_status()
        route_data = route_response.json()
        
        # Check status based on API mode
        if api_mode == "bicycling":
            # Cycling API uses different response structure
            if "errcode" in route_data and route_data["errcode"] != 0:
                return f"Error: Could not get route information: {route_data.get('errmsg', 'Unknown error')}"
        else:
            # Other APIs use status field
            if "status" in route_data and route_data["status"] != "1":
                return f"Error: Could not get route information: {route_data.get('info', 'Unknown error')}"
        
        # Extract duration based on mode
        if api_mode == "transit":
            # For transit (bus)
            if "route" in route_data and route_data["route"].get("transits"):
                transit = route_data["route"]["transits"][0]
                duration = transit.get("duration", 0)
                distance = transit.get("distance", 0)
            else:
                return "Error: No transit route found"
        elif api_mode == "bicycling":
            # For cycling
            if "data" in route_data and route_data["data"].get("paths"):
                path = route_data["data"]["paths"][0]
                duration = path.get("duration", 0)
                distance = path.get("distance", 0)
            else:
                return "Error: No cycling route found"
        else:
            # For driving, walking, and electric car
            if "route" in route_data and route_data["route"].get("paths"):
                path = route_data["route"]["paths"][0]
                duration = path.get("duration", 0)
                distance = path.get("distance", 0)
            else:
                return "Error: No route found"
        
        # Convert duration to hours and minutes
        hours = int(duration) // 3600
        minutes = (int(duration) % 3600) // 60
        
        # Convert distance to kilometers
        distance_km = round(int(distance) / 1000, 1)
        
        # Get mode name in Chinese
        mode_names = {
            "driving": "驾车",
            "walking": "步行",
            "cycling": "骑行",
            "bus": "公交",
            "electric_car": "电动车"
        }
        
        return f"从{origin_formatted}到{destination_formatted}的{mode_names[mode]}行程：距离约{distance_km}公里，预计需要{hours}小时{minutes}分钟（注：显示的是实际找到的地点）"
    except Exception as e:
        return f"Error getting route information: {str(e)}"
