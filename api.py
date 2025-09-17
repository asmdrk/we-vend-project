# ignore this file
import requests


url = "https://analytics-services.prod.vendify.app/analytics"

payload = {
    "payload": {
        "action": "get.sales_analytics",
        "criteria": "qty",
        "time_gap": "day",
        "top_level_filter": {
            "type": "product",
            "range": "top_10"
        },
        "second_level_filter": {
            "type": "city"
        }
    }
}

headers = {
    "Content-Type": "application/json" 
}

response = requests.post(url, json=payload, headers=headers)

print(response.status_code)
print(response.json()) 
