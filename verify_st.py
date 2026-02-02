
from sentence_transformers import SentenceTransformer

print("Attempting to load model on CPU explicitly...")
try:
    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    print("Success loading on CPU!")
except Exception as e:
    print(f"Error loading on CPU: {e}")

print("\nAttempting to load model with default device...")
try:
    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("Success loading with default!")
except Exception as e:
    print(f"Error loading with default: {e}")
