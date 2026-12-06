import json

from django.conf import settings
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services


class WebhookView(APIView):
    """Recebe os eventos `push` e `pull_request` do GitHub. A assinatura substitui o login."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        segredo = settings.GITHUB_WEBHOOK_SECRET
        if not segredo:
            return Response(
                {"detail": "O webhook do GitHub não está configurado."},
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        corpo = request.body
        if not services.assinatura_valida(
            corpo, request.headers.get("X-Hub-Signature-256", ""), segredo
        ):
            return Response({"detail": "Assinatura inválida."}, status.HTTP_403_FORBIDDEN)
        try:
            carga = json.loads(corpo)
        except json.JSONDecodeError:
            return Response({"detail": "Corpo inválido."}, status.HTTP_400_BAD_REQUEST)
        evento = request.headers.get("X-GitHub-Event", "")
        if evento == "ping":
            return Response({"detail": "pong"})
        if evento == "push":
            return Response({"ligacoes": services.registar_push(carga)})
        if evento == "pull_request":
            return Response({"ligacoes": services.registar_pull_request(carga)})
        return Response({"detail": "Evento ignorado."}, status.HTTP_202_ACCEPTED)
