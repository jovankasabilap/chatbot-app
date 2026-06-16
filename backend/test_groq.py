import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('OPENAI_API_KEY')
provider = os.getenv('AI_PROVIDER')
url = "https://api.groq.com/openai/v1/chat/completions"
model = "llama3-8b-8192"

print(f"Testing with Provider: {provider}")
print(f"API Key start: {api_key[:10]}...")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}
data = {
    "model": model,
    "messages": [{"role": "user", "content": "Halo, ini tes koneksi."}],
    "temperature": 0.7
}

try:
    response = requests.post(url, headers=headers, json=data, timeout=10)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print("Success!")
        print("Response:", response.json()['choices'][0]['message']['content'])
    else:
        print("Error details:", response.text)
except Exception as e:
    print("Exception:", str(e))
