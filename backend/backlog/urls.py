from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import SprintViewSet, WorkspaceView

router = SimpleRouter(trailing_slash=False)
router.register("sprints", SprintViewSet, basename="sprint")

urlpatterns = [
    path("equipas/<int:pk>/workspace", WorkspaceView.as_view(), name="workspace"),
    *router.urls,
]
