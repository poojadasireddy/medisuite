import requests
import json
import time
import os

def verify_pdf_gen():
    base_url = "http://localhost:5000"
    chat_url = f"{base_url}/api/chat"
    s = requests.Session()
    
    # 0. Reset Session
    print("Step 0: Resetting Session")
    reset_resp = s.post(f"{base_url}/api/reset").json()
    print(f"Reset response: {reset_resp}")
    
    # 1. Start Guided Mode
    print("Step 1: Selecting Guided Mode")
    payload = {"message": "1"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:200]}...")
    
    # 2. provide Patient name
    print("Step 2: Providing Patient Name")
    payload = {"message": "John Doe"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:100]}...")

    # 3. provide DOB
    print("Step 3: Providing DOB")
    payload = {"message": "01/01/1980"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:100]}...")

    # 4. provide Gender
    print("Step 4: Providing Gender")
    payload = {"message": "Male"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:100]}...")

    # 5. provide Insurance
    print("Step 5: Providing Insurance")
    payload = {"message": "Blue Cross"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:100]}...")

    # 6. provide Policy ID
    print("Step 6: Providing Policy ID")
    payload = {"message": "POL12345"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:100]}...")

    # 7. Confirm Patient Info
    print("Step 7: Confirming Patient Info")
    payload = {"message": "yes"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:100]}...")

    # 8. provide Clinical Notes
    print("Step 8: Providing Clinical Notes")
    payload = {"message": "Patient presents with a cough and fever. Diagnosed with Acute Bronchitis."}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:200]}...")

    # 9. Confirm codes
    print("Step 9: Confirming Codes")
    payload = {"message": "yes"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:200]}...")

    # 10. Review or move to claim
    print("Step 10: Moving to Claim")
    payload = {"message": "generate claim"}
    response = s.post(chat_url, json=payload).json()
    print(f"Assistant: {response.get('response')[:200]}...")
    
    if response.get('download_link'):
        print(f"SUCCESS! PDF Generated: {response.get('download_link')}")
    else:
        print("FAILED to generate PDF Link in response.")
        print(f"Full response: {response}")

if __name__ == "__main__":
    verify_pdf_gen()
