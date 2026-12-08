import requests

r = requests.post("http://localhost:11434/api/generate", json={
    "model": "llama3.2:latest",
    "prompt": "What is a bill of lading? Answer in one sentence.",
    "stream": False,
})
print(r.json()["response"])