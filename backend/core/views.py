from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import TeamMember
from .serializers import TeamMemberSerializer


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