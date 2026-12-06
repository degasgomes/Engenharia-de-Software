"""Métricas de engenharia de software (enunciado: Dashboards and Analytics)."""

from django.db.models import Avg, DurationField, ExpressionWrapper, F

from backlog.services import sprint_atual
from contas.models import Equipa
from pedidos.models import EstadoPedido, Pedido
from requisitos.models import EstadoStory, UserStory
from roadmap.models import Release

# Estados em que o pedido já passou pela aprovação do Gestor de Produto.
DEPOIS_DE_APROVADO = (
    EstadoPedido.APROVADO,
    EstadoPedido.PLANEADO,
    EstadoPedido.EM_DESENVOLVIMENTO,
    EstadoPedido.LANCADO,
)


def _dias(duracao):
    return None if duracao is None else round(duracao.total_seconds() / 86400, 1)


def _media(queryset, fim, inicio):
    """Média, em dias, entre dois campos de data."""
    duracao = ExpressionWrapper(F(fim) - F(inicio), output_field=DurationField())
    return _dias(queryset.aggregate(m=Avg(duracao))["m"])


def lead_time_dias():
    """Da submissão do pedido ao lançamento."""
    return _media(
        Pedido.objects.filter(data_lancamento__isnull=False), "data_lancamento", "data_submissao"
    )


def cycle_time_dias():
    """Do arranque da User Story (Em Progresso) à conclusão."""
    return _media(
        UserStory.objects.filter(data_inicio__isnull=False, data_conclusao__isnull=False),
        "data_conclusao",
        "data_inicio",
    )


def carga_da_equipa(equipa):
    """Story Points atribuídos a cada membro no Sprint atual, face à sua capacidade."""
    sprint = sprint_atual(equipa)
    atribuidos = {}
    if sprint:
        for story in sprint.user_stories.all():
            if story.responsavel_id:
                atribuidos[story.responsavel_id] = atribuidos.get(story.responsavel_id, 0) + (
                    story.story_points or 0
                )
    return {
        "equipa": equipa.nome,
        "sprint": sprint.numero if sprint else None,
        "membros": [
            {
                "id": m.id,
                "nome": m.nome,
                "capacidade_sp": m.capacidade_sp or 0,
                "story_points": atribuidos.get(m.id, 0),
            }
            for m in equipa.membros.all()
        ],
    }


def calcular(interno: bool):
    pedidos = Pedido.objects.all()
    por_estado = {e.value: pedidos.filter(estado=e.value).count() for e in EstadoPedido}
    stories = UserStory.objects.filter(pedido__release__isnull=False)
    concluidas = stories.filter(estado=EstadoStory.CONCLUIDO).count()
    releases = [
        {
            "id": r.id,
            "nome": r.nome,
            "publicada": r.publicada,
            "pedidos": r.pedidos.count(),
            "progresso": round(r.progresso() * 100),
        }
        for r in Release.objects.prefetch_related("pedidos__user_stories")
    ]
    return {
        "pedidos_submetidos": pedidos.count(),
        "pedidos_aprovados": pedidos.filter(estado__in=DEPOIS_DE_APROVADO).count(),
        "pedidos_rejeitados": por_estado[EstadoPedido.REJEITADO],
        "pedidos_por_estado": por_estado,
        "funcionalidades_por_release": releases,
        "lead_time_dias": lead_time_dias(),
        "cycle_time_dias": cycle_time_dias(),
        "progresso_roadmap": round(100 * concluidas / stories.count()) if stories.exists() else 0,
        "stories_em_risco": (
            sum(
                1
                for s in UserStory.objects.select_related("sprint").prefetch_related("depende_de")
                if s.em_risco
            )
            if interno
            else 0
        ),
        "carga_equipas": (
            [carga_da_equipa(e) for e in Equipa.objects.prefetch_related("membros")]
            if interno
            else []
        ),
    }
