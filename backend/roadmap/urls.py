from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import LinkPartilhaViewSet, ReleaseViewSet, RoadmapPublicoView

router = SimpleRouter(trailing_slash=False)
router.register("releases", ReleaseViewSet, basename="release")
router.register("roadmap/partilhas", LinkPartilhaViewSet, basename="partilha")

urlpatterns = [
    # O roadmap visual lê as Releases com os pedidos e os Milestones.
    path("roadmap", ReleaseViewSet.as_view({"get": "list"}), name="roadmap"),
    path("publico/roadmap/<str:token>", RoadmapPublicoView.as_view(), name="roadmap-publico"),
    *router.urls,
]
