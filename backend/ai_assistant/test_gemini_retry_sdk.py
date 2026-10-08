"""Optional installed-SDK regression check; fake transport and key, no .env reads."""

import importlib.util
import os
from pathlib import Path
import unittest
from unittest.mock import patch

try:
    import httpx
    from google import genai
except ImportError:
    genai = None

from .service import ChatError, create_interaction


@unittest.skipIf(genai is None, "google-genai is not installed in this Python environment")
class InstalledSDKRetryTests(unittest.TestCase):
    def test_configured_client_has_no_nested_sdk_retries(self):
        real_client = genai.Client
        for status, expected in ((503, 3), (400, 1), (408, 1), (501, 1)):
            requests = []

            def respond(request):
                requests.append(request)
                return httpx.Response(status, request=request, json={
                    "error": {"code": status, "message": "Test-only failure", "status": "UNAVAILABLE"}
                })

            def make_client(*args, **kwargs):
                kwargs["http_options"].base_url = "http://sdk-test.invalid"
                kwargs["http_options"].client_args = {"transport": httpx.MockTransport(respond)}
                return real_client(*args, **kwargs)

            spec = importlib.util.spec_from_file_location(
                "test_only_gemini_client", Path(__file__).with_name("gemini_client.py")
            )
            module = importlib.util.module_from_spec(spec)
            with self.subTest(status=status), patch.dict(os.environ, {"GEMINI_API_KEY": "test-only-not-a-real-key"}), patch(
                "dotenv.load_dotenv"
            ), patch.object(genai, "Client", side_effect=make_client), patch("ai_assistant.service.time.sleep"):
                spec.loader.exec_module(module)
                try:
                    self.assertIs(module.get_client(), module.client)
                    with self.assertRaises(ChatError):
                        create_interaction(module.client, model="test-only", input="test")
                    self.assertEqual(len(requests), expected)
                finally:
                    module.client.close()


if __name__ == "__main__":
    unittest.main()
