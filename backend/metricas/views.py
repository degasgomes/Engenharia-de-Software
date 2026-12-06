from rest_framework.response import Response
from rest_framework.views import APIView

from contas.models import Perfil

from . import services


class MetricasView(APIView):
    """GET /metricas: indicadores do Dashboard; a carga das equipas é só para a equipa interna."""

    def get(self, request):
        return Response(services.calcular(request.user.perfil != Perfil.CLIENTE))
