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


class ChatView(APIView):
    """Return message, executable UI requests and structured tool evidence separately."""

    parser_classes = [JSONParser]
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai_chat"

    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"message": "Please provide a valid chat request.", "actions": [],
                             "data": None, "error": {"code": "invalid_request", "details": serializer.errors}}, status=400)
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
            return Response({"message": str(exc), "actions": [], "data": None,
                             "error": {"code": exc.code}}, status=exc.status)
        except DatabaseError:
            return Response({"message": "Conversation storage is temporarily unavailable.",
                             "actions": [], "data": None, "error": {"code": "session_unavailable"}}, status=503)
        except Exception:
            return Response({"message": "The assistant could not complete this request.",
                             "actions": [], "data": None, "error": {"code": "assistant_error"}}, status=500)

    def handle_exception(self, exc):
        """Use a consistent, sanitised envelope for parser/throttle/method failures."""
        response = super().handle_exception(exc)
        response.data = {
            "message": "The chat request could not be processed.", "actions": [], "data": None,
            "error": {"code": "request_rejected", "status": response.status_code},
        }
        return response

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        return response
