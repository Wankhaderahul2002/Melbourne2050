import os

from dotenv import load_dotenv
from google import genai


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY is not set. "
        "Please add it to the backend .env file."
    )

gemini_client = genai.Client(api_key=api_key)


def get_client():
    return gemini_client