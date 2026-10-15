import logging

from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.response import Response

from .about_v3_content import get_about_v3_content
from .homepage_content import (
    get_home_page_content,
    get_iteration_2_home_page_content,
    get_iteration_3_home_page_content,
)
from .liveability_constants import (
    CURRENT_YEAR,
    DEFAULT_WEIGHTS,
    FACTOR_DEFINITIONS,
    MOCK_NOTICE,
    SUPPORTED_YEARS,
    WEIGHT_MAX,
    WEIGHT_MIN,
)
from .liveability_service import calculate_liveability_for_supported_years
from .liveability_v2_content import (
    LiveabilityV2ContentError,
    get_liveability_v2_config,
    get_liveability_v2_info,
)
from .liveability_v2_service import get_liveability_v2_scores
from .liveability_v3_content import (
    LiveabilityV3ContentError,
    get_liveability_v3_info,
)
from .liveability_v3_service import (
    get_liveability_v3_config,
    get_liveability_v3_positions,
)
from .area_geojson import get_area_feature_collection
from .models import TeamMember
from .serializers import LiveabilityCalculationSerializer, TeamMemberSerializer


logger = logging.getLogger(__name__)


def _server_error_response(message):
    return Response(
        {
            "success": False,
            "error": {
                "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "message": message,
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "ok",
        "service": "melbourne-2050-backend",
    })

@api_view(["GET"])
def team_members(request):
    members = TeamMember.objects.filter(is_active=True)
    serializer = TeamMemberSerializer(members, many=True)

    return Response({
        "success": True,
        "data": serializer.data,
    })


@api_view(["GET"])
def home(request):
    return Response({
        "success": True,
        "data": get_home_page_content(),
    })


@api_view(["GET"])
def home_v2(request):
    return Response({
        "success": True,
        "data": get_iteration_2_home_page_content(),
    })


@api_view(["GET"])
def home_v3(request):
    return Response({
        "success": True,
        "data": get_iteration_3_home_page_content(),
    })


@api_view(["GET"])
def about_v3(request):
    try:
        data = get_about_v3_content()
    except Exception:
        logger.exception("Unexpected v3 about page content failure")
        return _server_error_response("Unable to load about page content.")

    return Response({
        "success": True,
        "data": data,
    })


@api_view(["GET"])
def liveability_config(request):
    factors = [
        {
            "key": key,
            "label": definition["label"],
            "description": definition["description"],
            "weight": {
                "min": WEIGHT_MIN,
                "max": WEIGHT_MAX,
                "default": DEFAULT_WEIGHTS[key],
            },
        }
        for key, definition in FACTOR_DEFINITIONS.items()
    ]

    return Response({
        "success": True,
        "data": {
            "current_year": CURRENT_YEAR,
            "supported_years": SUPPORTED_YEARS,
            "factors": factors,
            "is_mock": True,
            "mock_notice": MOCK_NOTICE,
        },
    })


@api_view(["GET"])
def liveability_v2_config(request):
    try:
        data = get_liveability_v2_config()
    except Exception:
        logger.exception("Unexpected liveability v2 configuration failure")
        return _server_error_response("Unable to load liveability configuration.")

    return Response({
        "success": True,
        "data": data,
    })


@api_view(["GET"])
def liveability_v3_config(request):
    try:
        data = get_liveability_v3_config()
    except Exception:
        logger.exception("Unexpected liveability v3 configuration failure")
        return _server_error_response("Unable to load liveability configuration.")

    return Response({
        "success": True,
        "data": data,
    })


@api_view(["GET"])
def liveability_areas(request):
    return Response({
        "success": True,
        "data": get_area_feature_collection(),
    })


@api_view(["GET"])
def liveability_v2_areas(request):
    try:
        data = get_area_feature_collection()
    except Exception:
        logger.exception("Unexpected liveability v2 area data failure")
        return _server_error_response("Unable to load Greater Melbourne area data.")

    return Response({
        "success": True,
        "data": data,
    })


@api_view(["GET"])
def liveability_v3_areas(request):
    try:
        data = get_area_feature_collection()
    except Exception:
        logger.exception("Unexpected liveability v3 area data failure")
        return _server_error_response("Unable to load Greater Melbourne area data.")

    return Response({
        "success": True,
        "data": data,
    })


@api_view(["POST"])
def liveability_calculate(request):
    serializer = LiveabilityCalculationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    weights = serializer.validated_data["weights"]

    try:
        years = calculate_liveability_for_supported_years(weights)
    except Exception:
        logger.exception("Unexpected liveability calculation failure")
        raise

    return Response({
        "success": True,
        "data": {
            "is_mock": False,
            "years": years,
        },
    })


@api_view(["GET"])
def liveability_v2_scores(request):
    try:
        years = get_liveability_v2_scores()
    except Exception:
        logger.exception("Unexpected liveability v2 score data failure")
        return _server_error_response("Unable to load liveability score data.")

    return Response({
        "success": True,
        "data": {
            "years": years,
        },
    })


@api_view(["GET"])
def liveability_v3_positions(request):
    try:
        years = get_liveability_v3_positions()
    except Exception:
        logger.exception("Unexpected liveability v3 position data failure")
        return _server_error_response("Unable to load liveability position data.")

    return Response({
        "success": True,
        "data": {
            "years": years,
        },
    })


@api_view(["GET"])
def liveability_v2_info(request):
    try:
        data = get_liveability_v2_info()
    except LiveabilityV2ContentError:
        logger.exception("Invalid liveability v2 information configuration")
        return _server_error_response(
            "Liveability information configuration is invalid."
        )
    except Exception:
        logger.exception("Unexpected liveability v2 information failure")
        return _server_error_response("Unable to load liveability information.")

    return Response({
        "success": True,
        "data": data,
    })


@api_view(["GET"])
def liveability_v3_info(request):
    try:
        data = get_liveability_v3_info()
    except LiveabilityV3ContentError:
        logger.exception("Invalid liveability v3 information configuration")
        return _server_error_response(
            "Liveability information configuration is invalid."
        )
    except Exception:
        logger.exception("Unexpected liveability v3 information failure")
        return _server_error_response("Unable to load liveability information.")

    return Response({
        "success": True,
        "data": data,
    })
