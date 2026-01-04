import requests

url = "http://localhost:11434/api/generate"

payload = {
    "model": "llama3.1",
    "prompt": "Explícame qué es ETL en términos simples",
    "stream": False
}

response = requests.post(url, json=payload)
print(response.json()["response"])
