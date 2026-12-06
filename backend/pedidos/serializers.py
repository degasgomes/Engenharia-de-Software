from django.db import transaction
from rest_framework import serializers

from contas.models import Perfil
from requisitos.serializers import ligacao_para_dados

from . import services
from .models import Anexo, Categoria, Pedido, TransicaoEstado, VersaoPedido

TAMANHO_MAXIMO_ANEXO = 10 * 1024 * 1024  # 10 MB


class AnexoSerializer(serializers.ModelSerializer):
    url = serializers.FileField(source="ficheiro", read_only=True)

    class Meta:
        model = Anexo
        fields = ["id", "nome_ficheiro", "url"]


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nome"]


class PedidoSerializer(serializers.ModelSerializer):
    autor = serializers.CharField(source="autor.nome", read_only=True)
    categoria = serializers.CharField(source="categoria.nome", read_only=True, default=None)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    total_votos = serializers.IntegerField(read_only=True)
    votado = serializers.BooleanField(read_only=True)
    aceita_votos = serializers.BooleanField(read_only=True)
    anexos = AnexoSerializer(many=True, read_only=True)
    release_nome = serializers.CharField(source="release.nome", read_only=True, default=None)
    user_stories = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()
    sugestoes_ia = serializers.SerializerMethodField()
    ligacoes_github = serializers.SerializerMethodField()
    pode_editar = serializers.SerializerMethodField()

    def get_tags(self, pedido) -> list:
        return sorted(t.nome for t in pedido.tags.all())

    def get_sugestoes_ia(self, pedido):
        # A triagem com IA é para o Gestor de Produto; os restantes perfis não a veem.
        request = self.context.get("request")
        if request and request.user.perfil == Perfil.GESTOR_PRODUTO:
            return pedido.sugestoes_ia
        return None

    def get_ligacoes_github(self, pedido) -> list:
        # Rastreabilidade: pedido → commits e pull requests, diretos ou via User Stories (US 3.2).
        ligacoes = list(pedido.ligacoes_github.all())
        for story in pedido.user_stories.all():
            ligacoes.extend(story.ligacoes_github.all())
        return [
            ligacao_para_dados(item)
            for item in sorted(ligacoes, key=lambda x: x.data, reverse=True)
        ]

    def get_pode_editar(self, pedido) -> bool:
        request = self.context.get("request")
        return bool(request) and services.pode_editar(request.user, pedido)

    def get_user_stories(self, pedido) -> list:
        # Rastreabilidade: pedido → User Stories (US 3.1).
        return [
            {"id": s.id, "descricao": s.descricao, "estado": s.get_estado_display()}
            for s in pedido.user_stories.all()
        ]

    class Meta:
        model = Pedido
        fields = [
            "id",
            "titulo",
            "problema",
            "estado",
            "estado_display",
            "esforco",
            "impacto",
            "data_submissao",
            "justificacao_rejeicao",
            "autor",
            "autor_id",
            "categoria",
            "categoria_id",
            "total_votos",
            "votado",
            "aceita_votos",
            "anexos",
            "release",
            "release_nome",
            "data_lancamento",
            "user_stories",
            "tags",
            "duplicado_de",
            "sugestoes_ia",
            "ligacoes_github",
            "pode_editar",
        ]
        read_only_fields = fields


class SubmeterPedidoSerializer(serializers.ModelSerializer):
    """US 2.1: título e problema obrigatórios; categoria e anexo opcionais."""

    anexo = serializers.FileField(write_only=True, required=False)
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), required=False, allow_null=True
    )
    tags = serializers.ListField(
        child=serializers.CharField(max_length=60, allow_blank=True),
        required=False,
        write_only=True,
    )

    class Meta:
        model = Pedido
        fields = ["id", "titulo", "problema", "categoria", "anexo", "tags"]

    def validate_titulo(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("O título é obrigatório.")
        return valor.strip()

    def validate_problema(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("A descrição do problema é obrigatória.")
        return valor.strip()

    def validate_anexo(self, ficheiro):
        if ficheiro.size > TAMANHO_MAXIMO_ANEXO:
            raise serializers.ValidationError("O anexo não pode ter mais de 10 MB.")
        return ficheiro

    @transaction.atomic
    def create(self, validated_data):
        ficheiro = validated_data.pop("anexo", None)
        tags = validated_data.pop("tags", [])
        pedido = Pedido.objects.create(autor=self.context["request"].user, **validated_data)
        services.definir_tags(pedido, tags)
        if ficheiro:
            Anexo.objects.create(pedido=pedido, nome_ficheiro=ficheiro.name, ficheiro=ficheiro)
        return pedido


class AvaliacaoSerializer(serializers.ModelSerializer):
    """PB 07: o Gestor de Produto define esforço e impacto (1 a 5)."""

    class Meta:
        model = Pedido
        fields = ["esforco", "impacto"]
        extra_kwargs = {"esforco": {"required": True}, "impacto": {"required": True}}


class RejeicaoSerializer(serializers.Serializer):
    justificacao = serializers.CharField()


class EdicaoSerializer(serializers.Serializer):
    """US 1.4: todos os campos são opcionais; só os enviados são alterados."""

    titulo = serializers.CharField(max_length=200, required=False)
    problema = serializers.CharField(required=False)
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), required=False, allow_null=True
    )
    tags = serializers.ListField(
        child=serializers.CharField(max_length=60, allow_blank=True), required=False
    )

    def validate_titulo(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("O título é obrigatório.")
        return valor.strip()

    def validate_problema(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("A descrição do problema é obrigatória.")
        return valor.strip()


class FusaoSerializer(serializers.Serializer):
    destino = serializers.PrimaryKeyRelatedField(queryset=Pedido.objects.all())


class VersaoSerializer(serializers.ModelSerializer):
    autor = serializers.CharField(source="autor.nome", read_only=True, default=None)

    class Meta:
        model = VersaoPedido
        fields = ["id", "numero", "titulo", "problema", "categoria", "tags", "autor", "data"]


class TransicaoSerializer(serializers.ModelSerializer):
    de_display = serializers.CharField(source="get_de_display", read_only=True)
    para_display = serializers.CharField(source="get_para_display", read_only=True)

    class Meta:
        model = TransicaoEstado
        fields = ["id", "de", "de_display", "para", "para_display", "data"]
