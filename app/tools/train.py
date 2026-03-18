from langchain.tools import tool
import urllib3
import urllib.parse
import os
import json
from dotenv import load_dotenv

load_dotenv()

@tool
def get_train_tickets(start: str, end: str, date: str, ishigh: str = "0") -> str:
    """Get train tickets information between two cities.

    Args:
        start: The departure city or station
        end: The destination city or station
        date: The travel date in YYYY-MM-DD format
        ishigh: Whether to only search for high-speed trains (1 for yes, 0 for no)
    """

    appcode = os.getenv("TRAIN_API_APPCODE")
    if not appcode:
        return "Error: TRAIN_API_APPCODE not set in .env file"

    host = 'https://jmhccx.market.alicloudapi.com'
    path = '/train-query/ticket'
    url = host + path

    http = urllib3.PoolManager()
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Authorization': 'APPCODE ' + appcode
    }
    bodys = {
        'start': start,
        'end': end,
        'ishigh': ishigh,
        'date': date
    }
    post_data = urllib.parse.urlencode(bodys).encode('utf-8')

    try:
        response = http.request('POST', url, body=post_data, headers=headers)
        content = response.data.decode('utf-8')
        
        # Parse the JSON response
        data = json.loads(content)
        
        if data.get('code') != 200:
            return f"Error: {data.get('msg', 'Unknown error')}"
        
        # Format the response in a user-friendly way
        result = f"火车票查询结果：\n"
        result += f"日期：{data['data']['date']}\n"
        result += f"出发站：{data['data']['start']}\n"
        result += f"到达站：{data['data']['end']}\n"
        result += "\n列车信息：\n"
        
        for train in data['data']['list']:
            result += f"\n车次：{train['trainno']} ({train['type']})\n"
            result += f"出发站：{train['departstation']} ({train['departuretime']})\n"
            result += f"到达站：{train['terminalstation']} ({train['arrivaltime']})\n"
            result += f"用时：{train['costtime']}\n"
            result += f"始发站：{train['station']}\n"
            result += f"终点站：{train['endstation']}\n"
            result += "余票信息：\n"
            
            # Ticket types mapping
            ticket_types = {
                'yz': '硬座',
                'wz': '无座',
                'rw': '软卧',
                'ze': '二等座',
                'swz': '商务座',
                'yw': '硬卧',
                'zy': '一等座'
            }
            
            for ticket_type, chinese_name in ticket_types.items():
                if ticket_type in train:
                    ticket = train[ticket_type]
                    price = ticket.get('price', '--')
                    num = ticket.get('num', '--')
                    result += f"  {chinese_name}：票价 {price}，余票 {num}\n"
        
        return result
    except json.JSONDecodeError:
        return f"Error: Invalid response format from API"
    except Exception as e:
        return f"Error getting train tickets: {str(e)}"
