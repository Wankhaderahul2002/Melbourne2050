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
            if request.path != "/api/ai/chat/":
                raise
            return JsonResponse(
                {"message": "Conversation storage is temporarily unavailable.",
                 "actions": [], "data": None, "error": {"code": "session_unavailable"}},
                status=503, headers={"Cache-Control": "no-store"},
            )
