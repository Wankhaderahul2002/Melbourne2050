"""Optional installed-SDK regression check; fake transport and key, no .env reads."""

import importlib.util
import json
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
        for status, expected in ((429, 3), (503, 3), (400, 1), (403, 1), (408, 1), (501, 1),
                                 ("timeout", 3), ("429_then_timeout", 3), ("connection_error", 1), ("503_with_fallback", 4)):
            requests = []

            def respond(request):
                requests.append(request)
                if status == "timeout" or status == "429_then_timeout" and len(requests) > 1:
                    raise httpx.ReadTimeout("Test-only timeout", request=request)
                if status == "connection_error":
                    raise httpx.ConnectError("Test-only connection failure", request=request)
                http_status = 429 if status == "429_then_timeout" else 503 if status == "503_with_fallback" else status
                return httpx.Response(http_status, request=request, json={
                    "error": {"code": http_status, "message": "Test-only failure", "status": "UNAVAILABLE"}
                })

            def make_client(*args, **kwargs):
                kwargs["http_options"].base_url = "http://sdk-test.invalid"
                kwargs["http_options"].client_args = {"transport": httpx.MockTransport(respond)}
                return real_client(*args, **kwargs)

            spec = importlib.util.spec_from_file_location(
                "test_only_gemini_client", Path(__file__).with_name("gemini_client.py")
            )
            module = importlib.util.module_from_spec(spec)
            fallback = "gemma-4-26b-a4b-it" if status == "503_with_fallback" else ""
            with self.subTest(status=status), patch.dict(os.environ, {"GEMINI_API_KEY": "test-only-not-a-real-key", "GEMINI_FALLBACK_MODEL": fallback}), patch(
                "dotenv.load_dotenv"
            ), patch.object(genai, "Client", side_effect=make_client), patch("ai_assistant.service.time.sleep") as sleep:
                spec.loader.exec_module(module)
                try:
                    self.assertIs(module.get_client(), module.client)
                    with self.assertRaises(ChatError) as caught:
                        create_interaction(module.client, model="test-only", input="test", timeout=90)
                    self.assertEqual(len(requests), expected)
                    expected_status = 429 if status == 429 else 503 if expected >= 3 else 502
                    self.assertEqual(caught.exception.status, expected_status)
                    self.assertEqual([item.args[0] for item in sleep.call_args_list], [0.5, 1.0] if expected >= 3 else [])
                    self.assertTrue(all(request.extensions["timeout"]["read"] == 90 for request in requests))
                    self.assertEqual([json.loads(request.content)["model"] for request in requests],
                                     ["test-only"] * 3 + [fallback] if fallback else ["test-only"] * expected)
                finally:
                    module.client.close()


if __name__ == "__main__":
    unittest.main()
