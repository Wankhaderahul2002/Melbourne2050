import logging

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .homepage_content import get_home_page_content
from .liveability_constants import (
    CURRENT_YEAR,
    DEFAULT_WEIGHTS,
    FACTOR_DEFINITIONS,
    MOCK_NOTICE,
    SUPPORTED_YEARS,
    WEIGHT_MAX,
    WEIGHT_MIN,
)
from .liveability_service import calculate_area_liveability
from .mock_area_geojson import get_mock_area_feature_collection
from .models import TeamMember
from .serializers import LiveabilityCalculationSerializer, TeamMemberSerializer


logger = logging.getLogger(__name__)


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
def liveability_areas(request):
    return Response({
        "success": True,
        "data": get_mock_area_feature_collection(),
    })


@api_view(["POST"])
def liveability_calculate(request):
    serializer = LiveabilityCalculationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    year = serializer.validated_data["year"]
    weights = serializer.validated_data["weights"]

    try:
        areas = calculate_area_liveability(year, weights)
    except Exception:
        logger.exception("Unexpected liveability calculation failure")
        raise

    return Response({
        "success": True,
        "data": {
            "year": year,
            "weights": weights,
            "is_mock": True,
            "areas": areas,
        },
    })
