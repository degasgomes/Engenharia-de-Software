from django.db.models import Count, Exists, OuterRef
from rest_framework import generics, mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from colaboracao import services as colaboracao
from colaboracao.models import Comentario
from colaboracao.serializers import ComentarioSerializer
from contas.models import Perfil
from contas.permissions import EGestorProduto
from priorizacao import services as priorizacao
from priorizacao.models import Voto
from requisitos import services as requisitos
from requisitos.serializers import UserStorySerializer

from . import services
from .models import Categoria, Pedido, TransicaoInvalida
from .serializers import (
    AvaliacaoSerializer,
    CategoriaSerializer,
    EdicaoSerializer,
    FusaoSerializer,
    PedidoSerializer,
    RejeicaoSerializer,
    SubmeterPedidoSerializer,
    TransicaoSerializer,
    VersaoSerializer,
)


class PedidoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        votos_do_utilizador = Voto.objects.filter(
            pedido=OuterRef("pk"), utilizador=self.request.user
        )
        return (
            Pedido.objects.select_related("autor", "categoria", "release")
            .prefetch_related(
                "anexos",
                "user_stories__ligacoes_github",
                "tags",
                "ligacoes_github",
            )
            .annotate(
                total_votos=Count("votos__utilizador", distinct=True),
                votado=Exists(votos_do_utilizador),
            )
            .order_by("-total_votos", "-data_submissao")
        )

    def get_permissions(self):
        if self.action in ("partial_update", "aprovar", "rejeitar", "user_stories", "fundir"):
            return [EGestorProduto()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == "create":
            return SubmeterPedidoSerializer
        if self.action == "partial_update":
            return AvaliacaoSerializer
        return PedidoSerializer

    def _resposta(self, pedido, codigo=status.HTTP_200_OK):
        pedido = self.get_queryset().get(pk=pedido.pk)
        return Response(
            PedidoSerializer(pedido, context=self.get_serializer_context()).data, codigo
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        pedido = serializer.save()
        services.processar_submissao(pedido)
        return self._resposta(pedido, status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        pedido = self.get_object()
        serializer = AvaliacaoSerializer(pedido, data=request.data)
        serializer.is_valid(raise_exception=True)
        priorizacao.avaliar(pedido, **serializer.validated_data)
        return self._resposta(pedido)

    @action(detail=True, methods=["post"])
    def aprovar(self, request, pk=None):
        pedido = self.get_object()
        try:
            services.aprovar(pedido)
        except TransicaoInvalida as erro:
            raise ValidationError({"detail": str(erro)}) from erro
        return self._resposta(pedido)

    @action(detail=True, methods=["post"])
    def rejeitar(self, request, pk=None):
        pedido = self.get_object()
        serializer = RejeicaoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.rejeitar(pedido, serializer.validated_data["justificacao"])
        except TransicaoInvalida as erro:
            raise ValidationError({"detail": str(erro)}) from erro
        return self._resposta(pedido)

    @action(detail=True, methods=["post"], url_path="user-stories")
    def user_stories(self, request, pk=None):
        """US 1.3: gera o esboço de uma User Story com IA a partir de um pedido aprovado."""
        pedido = self.get_object()
        try:
            story = requisitos.gerar_user_story(pedido)
        except requisitos.PedidoNaoAprovado as erro:
            raise ValidationError({"detail": str(erro)}) from erro
        return Response(UserStorySerializer(story).data, status.HTTP_201_CREATED)

    @action(detail=True, methods=["patch"])
    def editar(self, request, pk=None):
        """US 1.4: o autor ou o Gestor de Produto edita; cada alteração gera uma versão."""
        pedido = self.get_object()
        autorizado = (
            request.user.id == pedido.autor_id or request.user.perfil == Perfil.GESTOR_PRODUTO
        )
        if not autorizado:
            raise PermissionDenied("Só o autor ou o Gestor de Produto edita o pedido.")
        dados = EdicaoSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        try:
            services.editar_pedido(pedido, request.user, dados.validated_data)
        except services.EdicaoNaoPermitida as erro:
            raise ValidationError({"detail": str(erro)}) from erro
        return self._resposta(pedido)

    @action(detail=True, methods=["get"])
    def versoes(self, request, pk=None):
        pedido = self.get_object()
        return Response(VersaoSerializer(pedido.versoes.select_related("autor"), many=True).data)

    @action(detail=True, methods=["get"])
    def historico(self, request, pk=None):
        pedido = self.get_object()
        return Response(TransicaoSerializer(pedido.transicoes.all(), many=True).data)

    @action(detail=True, methods=["get", "post"])
    def comentarios(self, request, pk=None):
        pedido = self.get_object()
        if request.method == "GET":
            lista = Comentario.objects.filter(pedido=pedido).select_related("autor")
            return Response(
                ComentarioSerializer(lista.prefetch_related("mencionados"), many=True).data
            )
        dados = ComentarioSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        comentario = colaboracao.comentar(pedido, request.user, dados.validated_data["texto"])
        return Response(ComentarioSerializer(comentario).data, status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def fundir(self, request, pk=None):
        """Triagem: marca este pedido como duplicado de outro e junta os votos."""
        pedido = self.get_object()
        dados = FusaoSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        try:
            services.fundir(pedido, dados.validated_data["destino"])
        except (services.FusaoInvalida, TransicaoInvalida) as erro:
            raise ValidationError({"detail": str(erro)}) from erro
        return self._resposta(pedido)

    @action(detail=True, methods=["post", "delete"])
    def votos(self, request, pk=None):
        pedido = self.get_object()
        # Diagrama de Sequência 3: POST insere o voto (201 Created se for novo),
        # DELETE retira-o (200 OK); ambos devolvem o pedido com o novo total.
        codigo = status.HTTP_200_OK
        try:
            if request.method == "POST":
                if priorizacao.votar(request.user, pedido):
                    codigo = status.HTTP_201_CREATED
            else:
                priorizacao.retirar_voto(request.user, pedido)
        except priorizacao.VotacaoFechada as erro:
            raise PermissionDenied(str(erro)) from erro
        return self._resposta(pedido, codigo)


class CategoriaListView(generics.ListAPIView):
    queryset = Categoria.objects.order_by("nome")
    serializer_class = CategoriaSerializer
    pagination_class = None
