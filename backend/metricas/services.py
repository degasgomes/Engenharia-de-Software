"""Métricas de engenharia de software (enunciado: Dashboards and Analytics)."""

from django.db.models import Avg, DurationField, ExpressionWrapper, F, Q, Sum
from django.utils import timezone

from backlog.models import Sprint
from backlog.services import sprint_atual
from colaboracao.models import Notificacao
from colaboracao.services import por_na_fila
from contas.models import Equipa, Perfil, Utilizador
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


def _duracao(fim, inicio):
    return ExpressionWrapper(F(fim) - F(inicio), output_field=DurationField())


def _media(queryset, fim, inicio):
    """Média, em dias, entre dois campos de data."""
    return _dias(queryset.aggregate(m=Avg(_duracao(fim, inicio)))["m"])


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


SPRINTS_NA_VELOCITY = 5


def velocity():
    """US 4.1: Story Points concluídos em cada um dos últimos Sprints de cada equipa."""
    sprints = (
        Sprint.objects.filter(data_inicio__lte=timezone.localdate())
        .select_related("equipa")
        .annotate(
            pontos=Sum(
                "user_stories__story_points",
                filter=Q(user_stories__estado=EstadoStory.CONCLUIDO),
            )
        )
        .order_by("equipa__nome", "data_inicio", "numero")
    )
    por_equipa = {}
    for sprint in sprints:
        por_equipa.setdefault(sprint.equipa_id, []).append(sprint)
    hoje = timezone.localdate()
    return [
        {
            "equipa": s.equipa.nome,
            "sprint": s.numero,
            "story_points": s.pontos or 0,
            "terminado": s.data_fim < hoje,
        }
        for lista in por_equipa.values()
        for s in lista[-SPRINTS_NA_VELOCITY:]
    ]


def _cycle_time_por_estimativa():
    """Cycle Time médio das stories concluídas, por número de Story Points."""
    concluidas = UserStory.objects.filter(
        estado=EstadoStory.CONCLUIDO,
        story_points__isnull=False,
        data_inicio__isnull=False,
        data_conclusao__isnull=False,
    )
    medias = (
        concluidas.values("story_points")
        .annotate(media=Avg(_duracao("data_conclusao", "data_inicio")))
        .order_by()
    )
    return {m["story_points"]: m["media"] for m in medias}


def _gestores_a_avisar(story):
    """Os Gestores de Projeto da equipa do Sprint; se não houver, todos os Gestores de Projeto."""
    gestores = Utilizador.objects.filter(perfil=Perfil.GESTOR_PROJETO, is_active=True)
    if story.sprint_id:
        da_equipa = gestores.filter(equipas=story.sprint.equipa_id)
        if da_equipa.exists():
            return list(da_equipa)
    return list(gestores)


def _decimal(valor):
    return str(valor).replace(".", ",")


def _avisar_atraso(story, alerta):
    # Marca a story antes de avisar, numa só operação na base de dados: se o Dashboard e o
    # Worker chegarem ao mesmo tempo, só um deles muda a marca e envia o aviso.
    marcadas = UserStory.objects.filter(pk=story.pk, alerta_atraso_enviado=False).update(
        alerta_atraso_enviado=True
    )
    if not marcadas:
        return
    story.alerta_atraso_enviado = True
    dias, media = _decimal(alerta["dias"]), _decimal(alerta["media_dias"])
    mensagem = (
        f'A US-{story.pk:03d} "{story.descricao[:60]}" está Em Progresso há {dias} dias, '
        f"acima da média de {media} dias das stories de {story.story_points} SP. "
        f"Risco de atraso na release {alerta['release']}."
    )
    gestores = _gestores_a_avisar(story)
    Notificacao.objects.bulk_create(
        [Notificacao(utilizador=g, pedido=story.pedido, mensagem=mensagem) for g in gestores]
    )
    for gestor in gestores:
        por_na_fila(
            f"Risco de atraso: US-{story.pk:03d}",
            f"Olá {gestor.nome},\n\n{mensagem}\n\nFeatureFlow",
            [gestor.email],
        )


def verificar_atrasos():
    """US 4.3: stories Em Progresso, de pedidos numa Release, há mais tempo do que o Cycle Time
    médio das stories concluídas com a mesma estimativa. Avisa os Gestores de Projeto uma vez
    por story e devolve todos os alertas em curso."""
    referencias = _cycle_time_por_estimativa()
    agora = timezone.now()
    em_curso = UserStory.objects.filter(
        estado=EstadoStory.EM_PROGRESSO,
        data_inicio__isnull=False,
        pedido__release__isnull=False,
        story_points__in=referencias,
    ).select_related("pedido__release", "sprint")
    alertas = []
    for story in em_curso:
        decorrido = agora - story.data_inicio
        media = referencias[story.story_points]
        if decorrido <= media:
            continue
        alerta = {
            "id": story.pk,
            "descricao": story.descricao,
            "story_points": story.story_points,
            "dias": _dias(decorrido),
            "media_dias": _dias(media),
            "release": story.pedido.release.nome,
        }
        if not story.alerta_atraso_enviado:
            _avisar_atraso(story, alerta)
        alertas.append(alerta)
    return alertas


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
        "velocity": velocity() if interno else [],
        # Abrir o Dashboard também verifica os atrasos: no Render não há Worker para o fazer.
        "alertas_atraso": verificar_atrasos() if interno else [],
        "carga_equipas": (
            [carga_da_equipa(e) for e in Equipa.objects.prefetch_related("membros")]
            if interno
            else []
        ),
    }
