from langchain.tools import tool
import numpy as np

@tool
def solve_tsp_with_time_windows(attractions: list, time_windows: dict, time_distances: dict, visit_durations: dict = None, start_time: str = "09:00") -> str:
    """Solve Traveling Salesman Problem with Time Windows (TSPTW) for attractions.

    Args:
        attractions: List of attraction names to visit
        time_windows: Dictionary mapping attraction names to their opening and closing times (e.g., {"Attraction A": {"open": "09:00", "close": "17:00"}})
        time_distances: Dictionary of time distances between attractions (e.g., {"Attraction A": {"Attraction B": 30, "Attraction C": 45}})
        visit_durations: Dictionary mapping attraction names to desired visit duration in minutes (e.g., {"Attraction A": 60, "Attraction B": 90})
        start_time: Start time for the tour (default: "09:00")
    """

    # Convert start time to minutes since midnight
    def time_to_minutes(time_str):
        hours, minutes = map(int, time_str.split(":"))
        return hours * 60 + minutes

    # Convert minutes to time string
    def minutes_to_time(minutes):
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours:02d}:{mins:02d}"

    # Get time window for an attraction
    def get_time_window(attraction):
        window = time_windows.get(attraction, {"open": "00:00", "close": "23:59"})
        return time_to_minutes(window["open"]), time_to_minutes(window["close"])

    # Get travel time between two attractions
    def get_travel_time(from_attraction, to_attraction):
        if from_attraction == to_attraction:
            return 0
        return time_distances.get(from_attraction, {}).get(to_attraction, 60)  # Default 60 minutes if not specified

    # Get visit duration for an attraction
    def get_visit_duration(attraction):
        return visit_durations.get(attraction, 60) if visit_durations else 60  # Default 60 minutes if not specified

    # Calculate simple heuristic solution (nearest neighbor with time window consideration)
    def solve_tsp_heuristic(attractions, start_time_minutes):
        unvisited = set(attractions)
        current = attractions[0]  # Start with first attraction
        unvisited.remove(current)
        route = [current]
        current_time = start_time_minutes

        while unvisited:
            best_attraction = None
            best_time = float('inf')

            for attraction in unvisited:
                travel_time = get_travel_time(current, attraction)
                arrival_time = current_time + travel_time
                open_time, close_time = get_time_window(attraction)
                visit_duration = get_visit_duration(attraction)
                
                # Check if attraction can be visited (arrival before closing)
                if arrival_time < close_time:
                    # Wait if arrival before opening
                    actual_arrival_time = max(arrival_time, open_time)
                    # Add visit time
                    total_time = actual_arrival_time + visit_duration
                    
                    if total_time < best_time:
                        best_time = total_time
                        best_attraction = attraction

            if best_attraction:
                route.append(best_attraction)
                unvisited.remove(best_attraction)
                current = best_attraction
                current_time = best_time
            else:
                # No more attractions can be visited
                break

        return route, current_time

    # Convert start time to minutes
    start_time_minutes = time_to_minutes(start_time)

    # Solve TSP with time windows
    route, end_time_minutes = solve_tsp_heuristic(attractions, start_time_minutes)

    # Calculate total time and create detailed itinerary
    itinerary = []
    current_time = start_time_minutes

    for i, attraction in enumerate(route):
        # Get time window for current attraction
        open_time, close_time = get_time_window(attraction)
        
        # Calculate arrival time
        if i == 0:
            arrival_time = current_time
        else:
            prev_attraction = route[i-1]
            travel_time = get_travel_time(prev_attraction, attraction)
            arrival_time = current_time + travel_time

        # Wait if arrival before opening
        actual_arrival_time = max(arrival_time, open_time)
        
        # Calculate departure time based on desired visit duration
        visit_duration = get_visit_duration(attraction)
        departure_time = actual_arrival_time + visit_duration

        # Check if we can visit this attraction
        if departure_time > close_time:
            itinerary.append(f"⚠️ {attraction}: 无法参观（时间不足）")
        else:
            itinerary.append(f"{i+1}. {attraction}: {minutes_to_time(actual_arrival_time)} - {minutes_to_time(departure_time)}")
            current_time = departure_time

    # Calculate total duration
    total_duration = end_time_minutes - start_time_minutes
    total_hours = total_duration // 60
    total_minutes = total_duration % 60

    # Create summary
    summary = f"\n最优路线规划：\n"
    for item in itinerary:
        summary += f"{item}\n"
    summary += f"\n总行程时间：{total_hours}小时{total_minutes}分钟"
    summary += f"\n参观景点数：{len([item for item in itinerary if '无法参观' not in item])}/{len(attractions)}"

    return summary
