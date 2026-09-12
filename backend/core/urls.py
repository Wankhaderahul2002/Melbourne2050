from django.urls import path

from .views import (
    health_check,
    home,
    home_v2,
    liveability_areas,
    liveability_calculate,
    liveability_config,
    team_members,
)


urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("team/", team_members, name="team-members"),
    path("v1/home/", home, name="home"),
    path("v2/home/", home_v2, name="home-v2"),
    path(
        "v1/liveability/config/",
        liveability_config,
        name="liveability-config",
    ),
    path(
        "v1/liveability/areas/",
        liveability_areas,
        name="liveability-areas",
    ),
    path(
        "v1/liveability/calculate/",
        liveability_calculate,
        name="liveability-calculate",
    ),
]
