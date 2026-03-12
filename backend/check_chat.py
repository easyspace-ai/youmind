import requests
import json

data = {"project_id": "d4a658df-a46a-41d1-ad29-a5ca3134541e", "message": "hello!"}
response = requests.post("http://127.0.0.1:8000/api/chat/stream", json=data, stream=True)
print("Status:", response.status_code)
for line in response.iter_lines():
    if line:
        print(line.decode('utf-8'))
