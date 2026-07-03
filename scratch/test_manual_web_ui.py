import requests
import json
import time

url = "http://localhost:8000/api/chat"
headers = {"Content-Type": "application/json"}

async def run_manual_test():
    conversation_id = None
    
    # Turn 1: Problem Discovery
    print("--- TURN 1: Initial Greeting & Idea ---")
    payload1 = {
        "message": "Hi! I want to build an agent to help with my job search.",
        "conversation_id": conversation_id
    }
    try:
        r1 = requests.post(url, json=payload1, headers=headers, timeout=30)
        if r1.status_code == 200:
            data = r1.json()
            conversation_id = data.get("conversation_id")
            print("AGENT:")
            print(data.get("response"))
            print(f"Conversation ID: {conversation_id}\n")
        else:
            print(f"Error Turn 1: {r1.status_code} - {r1.text}")
            return
    except Exception as e:
        print(f"Failed to connect to server: {e}")
        return
        
    print("Waiting 10 seconds to avoid rate limits...")
    time.sleep(10)
    
    # Turn 2: Providing details to get Recommendation (Lazy Blueprint)
    print("--- TURN 2: Answering questions to get recommendation ---")
    payload2 = {
        "message": "It takes me hours to tailor my resume and write cover letters for every single application. I do it manually today. I want a tool where I can paste a Job Description and it will automatically generate a tailored resume and cover letter. Success is when it takes less than 2 minutes.",
        "conversation_id": conversation_id
    }
    r2 = requests.post(url, json=payload2, headers=headers, timeout=30)
    if r2.status_code == 200:
        data = r2.json()
        print("AGENT:")
        print(data.get("response"))
        print("\n")
    else:
        print(f"Error Turn 2: {r2.status_code} - {r2.text}")
        return

    print("Waiting 10 seconds to avoid rate limits...")
    time.sleep(10)

    # Turn 3: Asking for the blueprint (Lazy Generation activation)
    print("--- TURN 3: Requesting the blueprint ---")
    payload3 = {
        "message": "Yes, please generate the copy-pasteable blueprint.",
        "conversation_id": conversation_id
    }
    r3 = requests.post(url, json=payload3, headers=headers, timeout=30)
    if r3.status_code == 200:
        data = r3.json()
        print("AGENT:")
        print(data.get("response"))
        print("\n")
    else:
        print(f"Error Turn 3: {r3.status_code} - {r3.text}")
        return

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_manual_test())
