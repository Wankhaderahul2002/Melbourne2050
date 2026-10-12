"""Keep chat session-save failures inside the documented JSON error contract."""

from django.contrib.sessions.exceptions import SessionInterrupted
from django.contrib.sessions.middleware import SessionMiddleware
from django.db import DatabaseError
from django.http import JsonResponse


class ChatSessionMiddleware(SessionMiddleware):
    """Preserve Django session behavior; only adapt errors for this chat endpoint."""

    def process_response(self, request, response):
        try:
            return super().process_response(request, response)
        except (DatabaseError, SessionInterrupted):
            if request.path not in ("/api/ai/chat/", "/api/v3/ai/chat/"):
                raise
            return JsonResponse(
                {"error": {
                    "code": "AI_UNAVAILABLE",
                    "message": "Conversation storage is temporarily unavailable.",
                }},
                status=503, headers={"Cache-Control": "no-store"},
            )
