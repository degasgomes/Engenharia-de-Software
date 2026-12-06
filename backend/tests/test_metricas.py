"""Sprint 5: métricas do Dashboard e workspace da equipa."""

from datetime import timedelta

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from backlog.models import Sprint
from colaboracao import services as colaboracao
from pedidos.models import EstadoPedido, Pedido
from requisitos.models import EstadoStory, UserStory

URL = "/api/v1/metricas"


def pedido_em(cliente, estado, **extra):
    return Pedido.objects.create(autor=cliente, titulo=estado, problema="p", estado=estado, **extra)


def test_aprovados_inclui_os_que_ja_avancaram(como, cliente):
    for estado in (
        EstadoPedido.APROVADO,
        EstadoPedido.PLANEADO,
        EstadoPedido.EM_DESENVOLVIMENTO,
        EstadoPedido.LANCADO,
        EstadoPedido.REJEITADO,
        EstadoPedido.EM_TRIAGEM,
    ):
        pedido_em(cliente, estado)
    dados = como(cliente).get(URL).data
    assert dados["pedidos_submetidos"] == 6
    assert dados["pedidos_aprovados"] == 4
    assert dados["pedidos_rejeitados"] == 1
    assert dados["pedidos_por_estado"]["EM_TRIAGEM"] == 1


def test_sem_dados_nao_ha_lead_nem_cycle_time(como, cliente):
    dados = como(cliente).get(URL).data
    assert dados["lead_time_dias"] is None and dados["cycle_time_dias"] is None
    assert dados["progresso_roadmap"] == 0


def test_lead_time_e_a_media_entre_submissao_e_lancamento(como, cliente):
    agora = timezone.now()
    pedido_em(
        cliente,
        EstadoPedido.LANCADO,
        data_submissao=agora - timedelta(days=10),
        data_lancamento=agora,
    )
    pedido_em(
        cliente,
        EstadoPedido.LANCADO,
        data_submissao=agora - timedelta(days=20),
        data_lancamento=agora,
    )
    assert como(cliente).get(URL).data["lead_time_dias"] == 15.0


def test_cycle_time_e_a_media_entre_arranque_e_conclusao(como, cliente, story):
    agora = timezone.now()
    UserStory.objects.filter(pk=story.pk).update(
        estado=EstadoStory.CONCLUIDO,
        data_inicio=agora - timedelta(days=4),
        data_conclusao=agora,
    )
    assert como(cliente).get(URL).data["cycle_time_dias"] == 4.0


def test_roadmap_e_funcionalidades_por_release(como, cliente, story, release):
    story.pedido.release = release
    story.pedido.save(update_fields=["release"])
    UserStory.objects.filter(pk=story.pk).update(estado=EstadoStory.CONCLUIDO)
    dados = como(cliente).get(URL).data
    assert dados["progresso_roadmap"] == 100
    assert dados["funcionalidades_por_release"] == [
        {"id": release.id, "nome": "v1.1", "publicada": False, "pedidos": 1, "progresso": 100}
    ]


def test_carga_das_equipas_so_para_a_equipa_interna(
    como, cliente, programador, sprint, story_pronta
):
    UserStory.objects.filter(pk=story_pronta.pk).update(
        sprint=sprint, responsavel=programador, story_points=5
    )
    Sprint.objects.filter(pk=sprint.pk).update(
        data_inicio=timezone.localdate() - timedelta(days=1),
        data_fim=timezone.localdate() + timedelta(days=5),
    )
    assert como(cliente).get(URL).data["carga_equipas"] == []
    equipas = como(programador).get(URL).data["carga_equipas"]
    assert equipas[0]["equipa"] == "Equipa Alfa" and equipas[0]["sprint"] == 1
    rui = next(m for m in equipas[0]["membros"] if m["nome"] == "Rui")
    assert rui["story_points"] == 5


def consultas_das_metricas(api, quantas, pedido, sprint):
    base = UserStory.objects.create(pedido=pedido, descricao="base", ordem_backlog=0)
    for i in range(quantas):
        nova = UserStory.objects.create(
            pedido=pedido, descricao=f"s{i}", ordem_backlog=i + 1, sprint=sprint
        )
        nova.depende_de.add(base)
    with CaptureQueriesContext(connection) as consultas:
        assert api.get(URL).status_code == 200
    UserStory.objects.all().delete()
    return len(consultas)


def test_metricas_nao_fazem_uma_consulta_por_story(como, programador, sprint, pedido_aprovado):
    """Sprint a acabar: o «em risco» precisa das dependências de cada story."""
    Sprint.objects.filter(pk=sprint.pk).update(
        data_inicio=timezone.localdate() - timedelta(days=5),
        data_fim=timezone.localdate() + timedelta(days=2),
    )
    api = como(programador)
    assert consultas_das_metricas(api, 2, pedido_aprovado, sprint) == consultas_das_metricas(
        api, 8, pedido_aprovado, sprint
    )


def test_metricas_exigem_sessao(api):
    assert api.get(URL).status_code == 401


# --- workspace da equipa ---------------------------------------------------------------------


def test_workspace_mostra_sprint_risco_e_conversa(como, programador, equipa, sprint, story_pronta):
    Sprint.objects.filter(pk=sprint.pk).update(
        data_inicio=timezone.localdate() - timedelta(days=10),
        data_fim=timezone.localdate() - timedelta(days=1),
    )
    UserStory.objects.filter(pk=story_pronta.pk).update(sprint=sprint)
    colaboracao.comentar(story_pronta.pedido, programador, "Já comecei.")
    dados = como(programador).get(f"/api/v1/equipas/{equipa.id}/workspace").data
    assert dados["equipa"]["nome"] == "Equipa Alfa"
    assert dados["sprint_atual"]["numero"] == 1
    assert [s["id"] for s in dados["em_risco"]] == [story_pronta.id]
    assert dados["comentarios_recentes"][0]["texto"] == "Já comecei."


def test_workspace_sem_sprints(como, programador, equipa):
    dados = como(programador).get(f"/api/v1/equipas/{equipa.id}/workspace").data
    assert dados["sprint_atual"] is None and dados["em_risco"] == []


def test_clientes_nao_veem_o_workspace(como, cliente, equipa):
    assert como(cliente).get(f"/api/v1/equipas/{equipa.id}/workspace").status_code == 403


def test_workspace_de_equipa_inexistente(como, programador):
    assert como(programador).get("/api/v1/equipas/999/workspace").status_code == 404
