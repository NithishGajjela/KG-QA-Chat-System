from google import genai
from config import GEMINI_API_KEY, EMBEDDING_MODEL

client = genai.Client(api_key=GEMINI_API_KEY)


def get_embedding(text: str) -> list[float] | None:
    """Return an embedding vector for the given text or None on failure."""
    try:
        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=text,
        )
        # response.data is typically a list with one embedding object
        emb = response.data[0].embedding
        return emb
    except Exception as e:
        # log error if needed
        print(f"Embedding error: {e}")
        return None
