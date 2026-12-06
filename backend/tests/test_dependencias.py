"""Sprint 5: dependências entre User Stories, stories bloqueadas e em risco."""

from datetime import timedelta

from django.utils import timezone

from backlog.models import Sprint
from requisitos.models import EstadoStory, UserStory

URL = "/api/v1/user-stories"


def nova(pedido, descricao, **extra):
    return UserStory.objects.create(pedido=pedido, descricao=descricao, **extra)


def test_definir_dependencia(como, gestor_projeto, story):
    base = nova(story.pedido, "Base")
    resposta = como(gestor_projeto).patch(f"{URL}/{story.id}", {"depende_de": [base.id]})
    assert resposta.status_code == 200
    assert resposta.data["depende_de"] == [base.id]
    assert resposta.data["bloqueada"] is True
    assert resposta.data["bloqueada_por"] == [base.id]


def test_story_bloqueada_nao_arranca(como, programador, story):
    base = nova(story.pedido, "Base")
    story.depende_de.add(base)
    resposta = como(programador).post(f"{URL}/{story.id}/estado", {"estado": "EM_PROGRESSO"})
    assert resposta.status_code == 400
    assert f"US-{base.id:03d}" in resposta.data["detail"]
    story.refresh_from_db()
    assert story.estado == EstadoStory.A_FAZER


def test_story_arranca_quando_a_dependencia_conclui(como, programador, story):
    base = nova(story.pedido, "Base", estado=EstadoStory.CONCLUIDO)
    story.depende_de.add(base)
    resposta = como(programador).post(f"{URL}/{story.id}/estado", {"estado": "EM_PROGRESSO"})
    assert resposta.status_code == 200 and resposta.data["bloqueada"] is False


def test_story_sem_dependencias_nao_esta_bloqueada(story):
    assert story.bloqueada is False and story.bloqueada_por() == []


def test_story_nao_depende_de_si_propria(como, gestor_projeto, story):
    resposta = como(gestor_projeto).patch(f"{URL}/{story.id}", {"depende_de": [story.id]})
    assert resposta.status_code == 400


def test_ciclo_de_dependencias_e_recusado(como, gestor_projeto, story):
    outra = nova(story.pedido, "Outra")
    outra.depende_de.add(story)
    resposta = como(gestor_projeto).patch(f"{URL}/{story.id}", {"depende_de": [outra.id]})
    assert resposta.status_code == 400 and "ciclo" in str(resposta.data["depende_de"])


def test_ciclo_indireto_e_recusado(como, gestor_projeto, story):
    b, c = nova(story.pedido, "B"), nova(story.pedido, "C")
    b.depende_de.add(story)
    c.depende_de.add(b)
    resposta = como(gestor_projeto).patch(f"{URL}/{story.id}", {"depende_de": [c.id]})
    assert resposta.status_code == 400


def test_so_os_gestores_definem_dependencias(como, programador, story):
    base = nova(story.pedido, "Base")
    assert (
        como(programador).patch(f"{URL}/{story.id}", {"depende_de": [base.id]}).status_code == 403
    )


def _sprint(equipa, fim):
    return Sprint.objects.create(
        equipa=equipa, numero=9, objetivo="x", data_inicio=fim - timedelta(days=10), data_fim=fim
    )


def test_story_de_um_sprint_terminado_esta_em_risco(equipa, story):
    story.sprint = _sprint(equipa, timezone.localdate() - timedelta(days=1))
    assert story.em_risco is True
    story.estado = EstadoStory.CONCLUIDO
    assert story.em_risco is False


def test_story_bloqueada_a_terminar_o_sprint_esta_em_risco(equipa, story):
    story.sprint = _sprint(equipa, timezone.localdate() + timedelta(days=2))
    assert story.em_risco is False
    story.depende_de.add(nova(story.pedido, "Base"))
    assert story.em_risco is True


def test_story_sem_sprint_nunca_esta_em_risco(story):
    assert story.em_risco is False
