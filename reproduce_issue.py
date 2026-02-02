
import os
from openai import OpenAI

# Mock API key for testing instantiation
os.environ["OPENAI_API_KEY"] = "test-key"

try:
    print("Attempting to initialize OpenAI client...")
    client = OpenAI(api_key="test-key")
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
