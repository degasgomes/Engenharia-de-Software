from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import MencionaveisView, NotificacaoViewSet

router = SimpleRouter(trailing_slash=False)
router.register("notificacoes", NotificacaoViewSet, basename="notificacao")

urlpatterns = [path("mencionaveis", MencionaveisView.as_view(), name="mencionaveis"), *router.urls]
