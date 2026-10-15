import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY is not set. "
        "Please add it to the backend .env file."
    )

# The service owns the bounded retry policy. Disable nested SDK retries so a
# three-attempt service call cannot silently become many more HTTP requests.
client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=1)),
)
# google-genai 2.28's Interactions bridge interprets attempts as retry count,
# unlike the parent client. Disable that generated client's retry config too.
client.interactions.sdk_configuration.retry_config = None


def get_client():
    return client
