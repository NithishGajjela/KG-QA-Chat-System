import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

# LLM Config
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash-lite")
MAX_CONTEXT = int(os.getenv("MAX_CONTEXT", "3000"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))
TOP_K = int(os.getenv("TOP_K", "3"))

# vector store settings
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "vector_store")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")

# Auth / Firebase
FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "")
FIREBASE_PRIVATE_KEY = os.getenv("FIREBASE_PRIVATE_KEY", "")
FIREBASE_CLIENT_EMAIL = os.getenv("FIREBASE_CLIENT_EMAIL", "")
DEV_MODE = os.getenv("DEV_MODE", "true").lower() in ("true", "1", "yes")
