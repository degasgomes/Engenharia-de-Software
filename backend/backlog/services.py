"""Serviços de domínio do backlog: Sprints e Definition of Ready."""

from django.db.models import Max, Prefetch
from django.utils import timezone

from colaboracao.models import Comentario
from requisitos.models import UserStory

from .models import Sprint


class StoryNaoPronta(Exception):
    """A story não cumpre a Definition of Ready (Diagrama de Sequência 4)."""


def criar_sprint(equipa, objetivo, data_inicio, data_fim):
    numero = (equipa.sprints.aggregate(m=Max("numero"))["m"] or 0) + 1
    return Sprint.objects.create(
        equipa=equipa, numero=numero, objetivo=objetivo, data_inicio=data_inicio, data_fim=data_fim
    )


def mover_para_sprint(sprint, story):
    """Entrar num Sprint exige estaPronta(); não muda o estado da story."""
    if not story.esta_pronta():
        raise StoryNaoPronta(
            "A story não cumpre a Definition of Ready: falta pelo menos um critério de aceitação."
        )
    story.sprint = sprint
    campos = ["sprint"]
    # O responsável tem de ser da equipa do Sprint; se não for, a story entra sem responsável.
    if story.responsavel_id and not sprint.equipa.membros.filter(pk=story.responsavel_id).exists():
        story.responsavel = None
        campos.append("responsavel")
    story.save(update_fields=campos)
    return story


def retirar_do_sprint(sprint, story):
    if story.sprint_id == sprint.id:
        story.sprint = None
        story.save(update_fields=["sprint"])
    return story


def sprints_com_stories():
    """Sprints com as stories, critérios, dependências e ligações já carregados (sem N+1)."""
    stories = UserStory.objects.select_related("pedido", "sprint", "responsavel").prefetch_related(
        "criterios", "depende_de", "ligacoes_github"
    )
    return Sprint.objects.select_related("equipa").prefetch_related(
        Prefetch("user_stories", queryset=stories), "equipa__membros"
    )


def sprint_atual(equipa):
    """O Sprint que está a decorrer; se não houver nenhum, o mais recente."""
    hoje = timezone.localdate()
    sprints = sprints_com_stories().filter(equipa=equipa)
    return sprints.filter(data_inicio__lte=hoje, data_fim__gte=hoje).first() or sprints.first()


def workspace(equipa):
    """Team workspace: Sprint atual, stories em risco ou bloqueadas e conversa recente."""
    atual = sprint_atual(equipa)
    stories = list(atual.user_stories.all()) if atual else []
    comentarios = (
        Comentario.objects.filter(pedido__user_stories__sprint__equipa=equipa)
        .select_related("autor", "pedido")
        .distinct()
        .order_by("-data")[:5]
    )
    return {
        "sprint_atual": atual,
        "sprints": list(equipa.sprints.all()),
        "em_risco": [s for s in stories if s.em_risco or s.bloqueada],
        "comentarios_recentes": list(comentarios),
    }
