import requests
import json

url = "http://localhost:8000/api/chat"
payload = {
    "message": "I want to organize all my research papers and have continuous memory across multiple chat sessions. Should I build a Single Agent? (Assume we have completed Step 1 - Problem Discovery. Please skip to Step 2 - Solution Assessment now.)"
}

headers = {
    "Content-Type": "application/json"
}

try:
    print(f"Sending POST request to {url}...")
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    if response.status_code == 200:
        data = response.json()
        print("\nSUCCESS: Received response from agent!")
        print("=" * 80)
        print("AGENT RESPONSE:")
        print(data.get("response"))
        print("=" * 80)
        print(f"Response Length (chars): {len(data.get('response', ''))}")
        print(f"Conversation ID: {data.get('conversation_id')}")
    else:
        print(f"\nERROR: Server returned status code {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"\nFailed to connect to server: {e}")
