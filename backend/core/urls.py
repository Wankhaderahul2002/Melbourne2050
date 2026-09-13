from django.urls import path

from .views import (
    health_check,
    home,
    home_v2,
    liveability_areas,
    liveability_calculate,
    liveability_config,
    liveability_v2_areas,
    liveability_v2_config,
    liveability_v2_info,
    liveability_v2_scores,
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
    path(
        "v2/liveability/config/",
        liveability_v2_config,
        name="liveability-v2-config",
    ),
    path(
        "v2/liveability/areas/",
        liveability_v2_areas,
        name="liveability-v2-areas",
    ),
    path(
        "v2/liveability/scores/",
        liveability_v2_scores,
        name="liveability-v2-scores",
    ),
    path(
        "v2/liveability/info/",
        liveability_v2_info,
        name="liveability-v2-info",
    ),
]
