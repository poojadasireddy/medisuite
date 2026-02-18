import os
from dotenv import load_dotenv
from mistralai import Mistral

def test_mistral_connection():
    load_dotenv()
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        print("❌ MISTRAL_API_KEY not found in .env")
        return

    print(f"Testing Mistral connection with API key: {api_key[:4]}...{api_key[-4:]}")
    try:
        client = Mistral(api_key=api_key)
        response = client.chat.complete(
            model="mistral-large-latest",
            messages=[{"role": "user", "content": "Say hello world"}]
        )
        print("✅ Mistral connection successful!")
        print(f"Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Mistral connection failed: {e}")

if __name__ == "__main__":
    test_mistral_connection()
