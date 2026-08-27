import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    request = context.get("request")

    path = request.path if request else "unknown"
    method = request.method if request else "unknown"

    # DRF already understands the exception
    if response is not None:
        logger.warning(
            "API error | method=%s path=%s status=%s",
            method,
            path,
            response.status_code,
        )

        return Response(
            {
                "success": False,
                "error": {
                    "status": response.status_code,
                    "details": response.data,
                },
            },
            status=response.status_code,
        )

    # Unexpected server-side exception
    logger.error(
        "Unhandled API exception | method=%s path=%s",
        method,
        path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return Response(
        {
            "success": False,
            "error": {
                "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "message": "An unexpected server error occurred.",
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )