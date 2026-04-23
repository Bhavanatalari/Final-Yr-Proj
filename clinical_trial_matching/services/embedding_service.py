from sentence_transformers import SentenceTransformer
import numpy as np
import json

# Load the fast MiniLM model for better performance
MODEL_NAME = 'all-MiniLM-L6-v2'
model = SentenceTransformer(MODEL_NAME, device='cpu')

def generate_embedding(text):
    """
    Generate embedding for the given text using fast MiniLM model.
    Uses all-MiniLM-L6-v2 for faster processing while maintaining accuracy.
    Truncates text to 2000 characters to prevent token overflow.
    Returns numpy array or None if error.
    """
    try:
        # Truncate text to prevent token overflow
        truncated_text = text[:2000] if len(text) > 2000 else text
        embedding = model.encode(truncated_text, convert_to_tensor=False)
        return np.array(embedding)
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def embedding_to_json(embedding):
    """Convert numpy embedding to JSON string for database storage"""
    if embedding is None:
        return None
    return json.dumps(embedding.tolist())

def json_to_embedding(json_str):
    """Convert JSON string back to numpy embedding"""
    if json_str is None:
        return None
    return np.array(json.loads(json_str))
