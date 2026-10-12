"""POST chat API using the existing Django session middleware."""

from copy import deepcopy
import json

from django.db import DatabaseError
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .serializers import ChatRequestSerializer
from .service import ChatError, chat
from .validators import validate_ui_action

SESSION_KEY = "ai_assistant"


def error_response(code, message, status):
    """Return the public error contract without internal/provider details."""
    return Response({"error": {"code": code, "message": message}}, status=status)


class ChatView(APIView):
    """Return message, executable UI requests and structured tool evidence separately."""

    parser_classes = [JSONParser]
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai_chat"

    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                "INVALID_REQUEST", "Please provide a valid chat request.", 400,
            )
        payload = serializer.validated_data
        try:
            state = {} if payload["reset_context"] else deepcopy(request.session.get(SESSION_KEY, {}))
            if "context" in payload:
                state["frontend_context"] = payload["context"]
            if "ui_state" in payload:
                state["ui_state"] = payload["ui_state"]
                state.pop("requested_ui_state", None)
                state["pending_actions"] = []
            result, updated_state = chat(payload["message"], state)
            # Validate before session mutation or response rendering; failures here
            # must not escape as an HTML traceback from the JSON renderer.
            if (not isinstance(result, dict) or set(result) != {"message", "actions", "data"}
                    or not isinstance(result["message"], str) or not result["message"].strip()
                    or not isinstance(result["actions"], list) or not isinstance(updated_state, dict)):
                raise ChatError("The assistant returned an invalid response.", "invalid_model_response")
            try:
                for action in result["actions"]:
                    validate_ui_action(action)
                json.dumps(result, allow_nan=False)
                json.dumps(updated_state, allow_nan=False)
            except (TypeError, ValueError):
                raise ChatError("The assistant returned an invalid response.", "invalid_model_response") from None
            request.session[SESSION_KEY] = updated_state
            request.session.set_expiry(3600)
            return Response(result)
        except ChatError as exc:
            if exc.status == 429:
                return error_response(
                    "RATE_LIMITED", "Too many assistant requests. Please try again shortly.", 429,
                )
            if exc.status == 503:
                return error_response("AI_UNAVAILABLE", str(exc), 503)
            return error_response(
                "INTERNAL_ERROR", "The assistant could not complete this request.", 500,
            )
        except DatabaseError:
            return error_response(
                "AI_UNAVAILABLE", "Conversation storage is temporarily unavailable.", 503,
            )
        except Exception:
            return error_response(
                "INTERNAL_ERROR", "The assistant could not complete this request.", 500,
            )

    def handle_exception(self, exc):
        """Use a consistent, sanitised envelope for parser/throttle/method failures."""
        response = super().handle_exception(exc)
        if response.status_code == 429:
            response.data = {"error": {
                "code": "RATE_LIMITED",
                "message": "Too many chat requests. Please try again shortly.",
            }}
        elif response.status_code in (400, 415):
            response.status_code = 400
            response.data = {"error": {
                "code": "INVALID_REQUEST",
                "message": "Please provide a valid chat request.",
            }}
        elif response.status_code >= 500:
            response.data = {"error": {
                "code": "AI_UNAVAILABLE" if response.status_code == 503 else "INTERNAL_ERROR",
                "message": "The assistant could not complete this request.",
            }}
        else:
            response.data = {"error": {
                "code": "INVALID_REQUEST",
                "message": "The chat request could not be processed.",
            }}
        return response

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        return response
