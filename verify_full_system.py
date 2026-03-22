import os
import json
import sys
from dotenv import load_dotenv
from mistralai import Mistral
import pytesseract

def verify_system():
    print("=== MediSuite AI Agent System Verification ===\n")
    
    # 1. Check .env and API Key
    load_dotenv()
    api_key = os.getenv("MISTRAL_API_KEY")
    if api_key:
        print(f"✅ Mistral API Key found: {api_key[:4]}...{api_key[-4:]}")
    else:
        print("❌ MISTRAL_API_KEY not found in .env")

    # 2. Check Data Files
    data_files = ["ICD10.json", "CPT4.json"]
    for df in data_files:
        if os.path.exists(df):
            print(f"✅ Data file found: {df}")
            try:
                with open(df, 'r') as f:
                    # Just peek at the first bit to ensure it's valid JSON
                    json.load(f)
                print(f"   - {df} is valid JSON")
            except Exception as e:
                print(f"   - ❌ Error loading {df}: {e}")
        else:
            print(f"❌ Data file missing: {df}")

    # 3. Check System Dependencies
    # Tesseract
    tesseract_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Users\pooja\AppData\Local\Tesseract-OCR\tesseract.exe'
    ]
    tesseract_found = False
    for path in tesseract_paths:
        if os.path.exists(path):
            print(f"✅ Tesseract found at: {path}")
            pytesseract.pytesseract.tesseract_cmd = path
            tesseract_found = True
            break
    if not tesseract_found:
        print("❌ Tesseract OCR not found. Please install it or update the path.")

    # Poppler
    # Check common paths or search results (if any)
    poppler_paths = [
        r'C:\Program Files\poppler-24.08.0\Library\bin',
        r'C:\poppler\Library\bin',
        r'C:\poppler\poppler-24.08.0\Library\bin'
    ]
    poppler_found = False
    for path in poppler_paths:
        if os.path.isdir(path):
            pdftocairo = os.path.join(path, "pdftocairo.exe")
            if os.path.exists(pdftocairo):
                print(f"✅ Poppler found at: {path}")
                poppler_found = True
                break
    if not poppler_found:
        print("⚠️ Poppler not found at expected locations. PDF processing might fail.")

    # 4. Try initializing the Agent
    print("\nAttempting to initialize MedicalCodingAgent...")
    try:
        from Agent import MedicalCodingAgent
        from mistral_implementation import MistralImplementation
        
        llm = MistralImplementation(api_key=api_key or "dummy-key")
        agent = MedicalCodingAgent(llm=llm)
        print("✅ MedicalCodingAgent initialized successfully!")
    except Exception as e:
        print(f"❌ Failed to initialize MedicalCodingAgent: {e}")

    print("\n=== Verification Complete ===")

if __name__ == "__main__":
    verify_system()
