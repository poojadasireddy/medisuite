import requests
import json
import time

def test_api():
    base_url = "http://localhost:5000"
    
    print(f"Testing API at {base_url}...")
    
    # 1. Test Root URL
    try:
        response = requests.get(base_url)
        if response.status_code == 200:
            print("✅ Root URL (/) is accessible.")
        else:
            print(f"❌ Root URL failed with status code: {response.status_code}")
    except Exception as e:
        print(f"❌ Failed to connect to Root URL: {e}")
        return

    # 2. Test Chat API
    chat_url = f"{base_url}/api/chat"
    payload = {"message": "Hello"}
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(chat_url, json=payload, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if "response" in data:
                print("✅ Chat API (/api/chat) is working.")
                print(f"   Response: {data['response'][:50]}...")
            else:
                print(f"❌ Chat API response missing 'response' field: {data}")
        else:
            print(f"❌ Chat API failed with status code: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Failed to connect to Chat API: {e}")

if __name__ == "__main__":
    # Wait a bit for server to be fully ready if just started
    time.sleep(2)
    test_api()
