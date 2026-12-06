from rest_framework import serializers

from contas.models import Perfil, Utilizador

from .models import CriterioAceitacao, EstadoStory, UserStory


class CriterioSerializer(serializers.ModelSerializer):
    """Critério de aceitação Dado/Quando/Então; os três campos são obrigatórios."""

    class Meta:
        model = CriterioAceitacao
        fields = ["id", "dado", "quando", "entao"]


class UserStorySerializer(serializers.ModelSerializer):
    criterios = CriterioSerializer(many=True, read_only=True)
    estado_display = serializers.CharField(source="get_estado_display", read_only=True)
    pronta = serializers.SerializerMethodField()
    pedido_titulo = serializers.CharField(source="pedido.titulo", read_only=True, default=None)
    pedido_estado = serializers.CharField(source="pedido.estado", read_only=True, default=None)
    responsavel_nome = serializers.CharField(
        source="responsavel.nome", read_only=True, default=None
    )
    sprint_numero = serializers.IntegerField(source="sprint.numero", read_only=True, default=None)
    responsavel = serializers.PrimaryKeyRelatedField(
        queryset=Utilizador.objects.exclude(perfil=Perfil.CLIENTE), required=False, allow_null=True
    )
    depende_de = serializers.PrimaryKeyRelatedField(
        many=True, queryset=UserStory.objects.all(), required=False
    )
    bloqueada = serializers.SerializerMethodField()
    bloqueada_por = serializers.SerializerMethodField()
    em_risco = serializers.SerializerMethodField()
    ligacoes_github = serializers.SerializerMethodField()

    class Meta:
        model = UserStory
        fields = [
            "id",
            "descricao",
            "story_points",
            "ordem_backlog",
            "data_prevista",
            "estado",
            "estado_display",
            "data_inicio",
            "data_conclusao",
            "gerada_por_ia",
            "pedido",
            "pedido_titulo",
            "pedido_estado",
            "sprint",
            "sprint_numero",
            "responsavel",
            "responsavel_nome",
            "criterios",
            "pronta",
            "depende_de",
            "bloqueada",
            "bloqueada_por",
            "em_risco",
            "ligacoes_github",
        ]
        # O estado muda em /estado e o Sprint em /sprints/{id}/user-stories, onde estão as regras.
        read_only_fields = [
            "ordem_backlog",
            "estado",
            "data_inicio",
            "data_conclusao",
            "gerada_por_ia",
            "sprint",
        ]

    def get_bloqueada(self, story) -> bool:
        return story.bloqueada

    def get_bloqueada_por(self, story) -> list:
        return [d.id for d in story.bloqueada_por()]

    def get_em_risco(self, story) -> bool:
        return story.em_risco

    def get_ligacoes_github(self, story) -> list:
        return [ligacao_para_dados(item) for item in story.ligacoes_github.all()]

    def get_pronta(self, story) -> bool:
        # Usa os critérios já carregados (prefetch) em vez de uma consulta por story.
        return len(story.criterios.all()) > 0

    def validate_descricao(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("A descrição é obrigatória.")
        return valor.strip()

    def validate(self, dados):
        responsavel = dados.get("responsavel")
        sprint = self.instance.sprint if self.instance else None
        if responsavel and sprint and not sprint.equipa.membros.filter(pk=responsavel.pk).exists():
            raise serializers.ValidationError(
                {"responsavel": f"{responsavel.nome} não é membro da equipa {sprint.equipa.nome}."}
            )
        self._validar_dependencias(dados.get("depende_de"))
        return dados

    def _validar_dependencias(self, destinos):
        """Uma story não depende de si própria nem fecha um ciclo de dependências."""
        if destinos is None or self.instance is None:
            return
        for destino in destinos:
            if destino.pk == self.instance.pk:
                raise serializers.ValidationError(
                    {"depende_de": "Uma story não pode depender de si própria."}
                )
            if _chega_a(destino, self.instance.pk):
                raise serializers.ValidationError(
                    {"depende_de": f"US-{destino.pk:03d} já depende desta story (ciclo)."}
                )


def _chega_a(origem, alvo_pk):
    """Segue as dependências de `origem`; há ciclo se se chegar a `alvo_pk`."""
    vistas, pilha = set(), [origem]
    while pilha:
        atual = pilha.pop()
        if atual.pk == alvo_pk:
            return True
        if atual.pk in vistas:
            continue
        vistas.add(atual.pk)
        pilha.extend(atual.depende_de.all())
    return False


def ligacao_para_dados(ligacao) -> dict:
    return {
        "id": ligacao.id,
        "tipo": ligacao.tipo,
        "referencia": ligacao.referencia,
        "mensagem": ligacao.mensagem,
        "autor": ligacao.autor,
        "url": ligacao.url,
        "data": ligacao.data,
        "user_story": ligacao.user_story_id,
    }


class EstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=EstadoStory.choices)


class MoverSerializer(serializers.Serializer):
    direcao = serializers.ChoiceField(choices=["cima", "baixo"])
