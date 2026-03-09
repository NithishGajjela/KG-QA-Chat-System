import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer(question: str, data: list[dict], max_retries: int = 3) -> str:
    """
    Use LLM to generate a natural language answer from graph query results.
    The LLM is instructed to answer ONLY from the provided data.
    """
    prompt = f"""You are a helpful assistant that answers questions using ONLY the provided graph database results.

Rules:
- Answer ONLY based on the data provided below
- If the data is empty or does not contain the answer, say "I could not find relevant information in the knowledge graph."
- Be clear, concise, and informative
- Do NOT make up or infer information not present in the data

Question:
{question}

Graph Data:
{data}
"""

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            return response.text or "Unable to generate an answer."
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 15
                print(f"Rate limited. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                raise

    return "Unable to generate an answer due to rate limits. Please try again."
