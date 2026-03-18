from langchain.tools import tool
import datetime

@tool
def get_current_date() -> str:
    """Get the current date and time.

    Returns:
        The current date in YYYY-MM-DD format and current time in HH:MM:SS format
    """
    now = datetime.datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    return f"Current date: {date_str}, current time: {time_str}"

@tool
def get_date_offset(days: int) -> str:
    """Get the date offset from today.

    Args:
        days: Number of days to offset from today (positive for future, negative for past)

    Returns:
        The date in YYYY-MM-DD format
    """
    target_date = datetime.datetime.now() + datetime.timedelta(days=days)
    return target_date.strftime("%Y-%m-%d")
