import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

# LLM Config
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.0-flash")
MAX_CONTEXT = int(os.getenv("MAX_CONTEXT", "3000"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))
TOP_K = int(os.getenv("TOP_K", "3"))
