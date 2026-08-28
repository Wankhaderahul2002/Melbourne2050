from django.urls import path

from .views import health_check, team_members


urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("team/", team_members, name="team-members"),
]