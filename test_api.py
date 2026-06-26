import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# List all available models
print("Available models:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"✅ {model.name}")

# Test with new model
model = genai.GenerativeModel('models/gemini-3.1-flash-lite')
response = model.generate_content("Say hello in 5 words")
print("\nTest response:", response.text)