
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Connect to Gemini
client = genai.Client(api_key=api_key)


def generate_ai_response(query, context=""):

    prompt = f"""
    You are a helpful AI assistant.

    Use the saved context below to answer the user's question.
    If the answer is not available in the saved context,
    answer using your general knowledge.
    Do not invent personal information.

    Saved Context:
    {context}

    User Question:
    {query}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


if __name__ == "__main__":
    answer = generate_ai_response(
        "What is Artificial Intelligence?",
        ""
    )
    print(answer)
