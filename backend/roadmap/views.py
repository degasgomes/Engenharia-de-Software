from django.shortcuts import get_object_or_404
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from contas.permissions import EGestor, LeituraParaTodosEscritaParaGestores
from pedidos.models import TransicaoInvalida

from . import services
from .models import LinkPartilha, Release
from .serializers import (
    AssociarPedidoSerializer,
    LinkPartilhaSerializer,
    MilestoneSerializer,
    ReleasePublicaSerializer,
    ReleaseSerializer,
)


class ReleaseViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """O roadmap: Releases com os seus pedidos e Milestones. Todos o veem; os Gestores gerem."""

    queryset = Release.objects.prefetch_related(
        "milestones", "pedidos__user_stories", "pedidos__categoria"
    )
    serializer_class = ReleaseSerializer
    permission_classes = [LeituraParaTodosEscritaParaGestores]
    pagination_class = None

    def _resposta(self, release, codigo=status.HTTP_200_OK):
        return Response(ReleaseSerializer(self.get_queryset().get(pk=release.pk)).data, codigo)

    def _executar(self, operacao, release, *args):
        try:
            operacao(release, *args)
        except (services.ReleaseJaPublicada, TransicaoInvalida) as erro:
            raise ValidationError({"detail": str(erro)}) from erro

    @action(detail=True, methods=["post"])
    def pedidos(self, request, pk=None):
        release = self.get_object()
        dados = AssociarPedidoSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        self._executar(services.associar_pedido, release, dados.validated_data["pedido"])
        return self._resposta(release, status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def milestones(self, request, pk=None):
        release = self.get_object()
        dados = MilestoneSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        services.criar_milestone(release, **dados.validated_data)
        return self._resposta(release, status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def publicar(self, request, pk=None):
        release = self.get_object()
        self._executar(services.publicar, release)
        return self._resposta(release)


class LinkPartilhaViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """US 1.4: os Gestores criam e revogam links só de leitura do roadmap."""

    queryset = LinkPartilha.objects.ativos()
    serializer_class = LinkPartilhaSerializer
    permission_classes = [EGestor]
    pagination_class = None

    def perform_create(self, serializer):
        serializer.save(criado_por=self.request.user)

    def perform_destroy(self, link):
        # Revogar em vez de apagar: fica o registo de quem partilhou e quando.
        link.revogar()


class RoadmapPublicoView(APIView):
    """GET /publico/roadmap/{token}: a Visão Executiva, sem sessão e sem poder alterar nada."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request, token):
        get_object_or_404(LinkPartilha.objects.ativos(), token=token)
        releases = Release.objects.prefetch_related("milestones", "pedidos__categoria")
        return Response({"releases": ReleasePublicaSerializer(releases, many=True).data})
