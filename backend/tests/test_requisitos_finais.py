"""Requisitos das Personas que faltavam na 1.0.0: Velocity (US 4.1), perfil, Visão Executiva
(US 1.1), partilha do roadmap sem conta (US 1.4) e alerta preditivo de atraso (US 4.3)."""

from datetime import timedelta

from django.utils import timezone

from backlog.models import Sprint
from colaboracao.models import Notificacao
from contas.models import Perfil, Utilizador
from metricas import services as metricas
from pedidos.models import Categoria
from requisitos.models import EstadoStory, UserStory
from roadmap.models import Milestone

METRICAS = "/api/v1/metricas"


def concluida(sprint, pontos, dias=2, **extra):
    fim = timezone.now() - timedelta(days=1)
    return UserStory.objects.create(
        sprint=sprint,
        descricao=f"Story de {pontos} SP",
        story_points=pontos,
        estado=EstadoStory.CONCLUIDO,
        data_inicio=fim - timedelta(days=dias),
        data_conclusao=fim,
        **extra,
    )


# --- US 4.1: Velocity -----------------------------------------------------------------------


def test_velocity_soma_os_pontos_concluidos_de_cada_sprint(como, gestor_projeto, sprint):
    hoje = timezone.localdate()
    segundo = Sprint.objects.create(
        equipa=sprint.equipa,
        numero=2,
        objetivo="Relatórios",
        data_inicio=hoje - timedelta(days=3),
        data_fim=hoje + timedelta(days=7),
    )
    concluida(sprint, 3)
    concluida(sprint, 5)
    concluida(segundo, 8)
    UserStory.objects.create(sprint=segundo, descricao="Por acabar", story_points=13)

    velocity = como(gestor_projeto).get(METRICAS).data["velocity"]

    # O Sprint em curso aparece, mas marcado: a média só conta os que terminaram.
    assert velocity == [
        {"equipa": "Equipa Alfa", "sprint": 1, "story_points": 8, "terminado": True},
        {"equipa": "Equipa Alfa", "sprint": 2, "story_points": 8, "terminado": False},
    ]


def test_velocity_mostra_so_os_ultimos_cinco_sprints(como, gestor_projeto, equipa):
    for numero in range(1, 8):
        inicio = timezone.localdate() - timedelta(days=14 * (8 - numero))
        Sprint.objects.create(
            equipa=equipa,
            numero=numero,
            objetivo="x",
            data_inicio=inicio,
            data_fim=inicio + timedelta(days=13),
        )
    velocity = como(gestor_projeto).get(METRICAS).data["velocity"]
    assert [v["sprint"] for v in velocity] == [3, 4, 5, 6, 7]


def test_clientes_nao_veem_a_velocity(como, cliente, sprint):
    concluida(sprint, 3)
    assert como(cliente).get(METRICAS).data["velocity"] == []


# --- Gerir perfil ---------------------------------------------------------------------------


def test_o_utilizador_muda_o_nome_mas_nao_o_email_nem_o_perfil(como, cliente):
    resposta = como(cliente).patch(
        "/api/v1/auth/eu",
        {"nome": "Sofia Lopes", "email": "outro@exemplo.pt", "perfil": Perfil.GESTOR_PRODUTO},
        format="json",
    )
    assert resposta.status_code == 200
    cliente.refresh_from_db()
    assert cliente.nome == "Sofia Lopes"
    assert cliente.email == "sofia@exemplo.pt"
    assert cliente.perfil == Perfil.CLIENTE


def test_o_nome_nao_pode_ficar_vazio(como, cliente):
    resposta = como(cliente).patch("/api/v1/auth/eu", {"nome": "  "}, format="json")
    assert resposta.status_code == 400


def test_mudar_a_palavra_passe_exige_a_atual(como, cliente):
    resposta = como(cliente).post(
        "/api/v1/auth/eu/palavra-passe",
        {"atual": "errada", "nova": "outra-senha-forte-456"},
        format="json",
    )
    assert resposta.status_code == 400
    cliente.refresh_from_db()
    assert cliente.check_password("senha-segura-123")


def test_a_nova_palavra_passe_tem_de_ser_forte(como, cliente):
    resposta = como(cliente).post(
        "/api/v1/auth/eu/palavra-passe",
        {"atual": "senha-segura-123", "nova": "123"},
        format="json",
    )
    assert resposta.status_code == 400


def test_mudar_a_palavra_passe(como, cliente):
    resposta = como(cliente).post(
        "/api/v1/auth/eu/palavra-passe",
        {"atual": "senha-segura-123", "nova": "outra-senha-forte-456"},
        format="json",
    )
    assert resposta.status_code == 204
    cliente.refresh_from_db()
    assert cliente.check_password("outra-senha-forte-456")


# --- US 1.1: Visão Executiva ----------------------------------------------------------------


def test_o_roadmap_indica_a_categoria_de_cada_pedido(como, cliente, pedido_aprovado, release):
    pedido_aprovado.categoria = Categoria.objects.create(nome="Relatórios")
    pedido_aprovado.release = release
    pedido_aprovado.save()
    pedidos = como(cliente).get("/api/v1/roadmap").data[0]["pedidos"]
    assert pedidos[0]["categoria"] == "Relatórios"


# --- US 1.4: partilha do roadmap sem conta --------------------------------------------------


def test_so_os_gestores_criam_links_de_partilha(como, cliente, programador):
    assert como(cliente).post("/api/v1/roadmap/partilhas").status_code == 403
    assert como(programador).post("/api/v1/roadmap/partilhas").status_code == 403


def test_o_link_mostra_o_roadmap_sem_conta_e_sem_detalhes_tecnicos(
    api, como, gestor, pedido_aprovado, release, story
):
    pedido_aprovado.categoria = Categoria.objects.create(nome="Relatórios")
    pedido_aprovado.release = release
    pedido_aprovado.save()
    Milestone.objects.create(release=release, nome="Beta", data="2026-11-20")
    token = como(gestor).post("/api/v1/roadmap/partilhas").data["token"]
    api.force_authenticate(None)

    resposta = api.get(f"/api/v1/publico/roadmap/{token}")

    assert resposta.status_code == 200
    (dados,) = resposta.data["releases"]
    assert dados["nome"] == "v1.1"
    assert dados["milestones"] == [{"nome": "Beta", "data": "2026-11-20"}]
    assert dados["pedidos"] == [
        {"titulo": "Exportar relatórios", "categoria": "Relatórios", "estado": "Aprovado"}
    ]
    assert "progresso" not in dados and "id" not in dados["pedidos"][0]


def test_o_link_nao_permite_editar(api, como, gestor):
    token = como(gestor).post("/api/v1/roadmap/partilhas").data["token"]
    api.force_authenticate(None)
    assert api.post(f"/api/v1/publico/roadmap/{token}", {}).status_code == 405


def test_um_link_revogado_deixa_logo_de_dar_acesso(api, como, gestor):
    link = como(gestor).post("/api/v1/roadmap/partilhas").data
    assert como(gestor).get("/api/v1/roadmap/partilhas").data[0]["token"] == link["token"]

    assert como(gestor).delete(f"/api/v1/roadmap/partilhas/{link['id']}").status_code == 204

    assert como(gestor).get("/api/v1/roadmap/partilhas").data == []
    api.force_authenticate(None)
    assert api.get(f"/api/v1/publico/roadmap/{link['token']}").status_code == 404


def test_um_link_inventado_nao_da_acesso(api, db):
    assert api.get("/api/v1/publico/roadmap/nao-existe").status_code == 404


# --- US 4.3: alerta preditivo de atraso ---------------------------------------------------


def em_progresso_ha(dias, pedido, sprint, pontos=3):
    return UserStory.objects.create(
        pedido=pedido,
        sprint=sprint,
        descricao="Exportar para Excel",
        story_points=pontos,
        estado=EstadoStory.EM_PROGRESSO,
        data_inicio=timezone.now() - timedelta(days=dias),
    )


def test_avisa_o_gestor_de_projeto_quando_a_story_passa_a_media(
    gestor_projeto, sprint, pedido_aprovado, release
):
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=2)
    concluida(sprint, 3, dias=4)
    story = em_progresso_ha(5, pedido_aprovado, sprint)

    alertas = metricas.verificar_atrasos()

    assert [a["id"] for a in alertas] == [story.id]
    (aviso,) = Notificacao.objects.filter(utilizador=gestor_projeto)
    assert f"US-{story.id:03d}" in aviso.mensagem and "v1.1" in aviso.mensagem
    assert aviso.pedido == pedido_aprovado


def test_o_aviso_so_e_enviado_uma_vez(gestor_projeto, sprint, pedido_aprovado, release):
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=2)
    em_progresso_ha(5, pedido_aprovado, sprint)

    metricas.verificar_atrasos()
    metricas.verificar_atrasos()

    assert Notificacao.objects.filter(utilizador=gestor_projeto).count() == 1


def test_nao_avisa_dentro_da_media(gestor_projeto, sprint, pedido_aprovado, release):
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=4)
    em_progresso_ha(1, pedido_aprovado, sprint)
    assert metricas.verificar_atrasos() == []
    assert not Notificacao.objects.exists()


def test_so_compara_com_stories_da_mesma_estimativa(
    gestor_projeto, sprint, pedido_aprovado, release
):
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 8, dias=1)
    em_progresso_ha(5, pedido_aprovado, sprint, pontos=3)
    assert metricas.verificar_atrasos() == []


def test_so_avisa_stories_de_pedidos_numa_release(gestor_projeto, sprint, pedido_aprovado):
    concluida(sprint, 3, dias=1)
    em_progresso_ha(5, pedido_aprovado, sprint)
    assert metricas.verificar_atrasos() == []


def test_sem_gestor_na_equipa_avisa_todos_os_gestores_de_projeto(
    gestor_projeto, sprint, pedido_aprovado, release
):
    sprint.equipa.membros.remove(gestor_projeto)
    outra = Utilizador.objects.create_user(
        "ana@exemplo.pt", "Ana", "senha-segura-123", perfil=Perfil.GESTOR_PROJETO
    )
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=1)
    em_progresso_ha(5, pedido_aprovado, sprint)

    metricas.verificar_atrasos()

    assert set(Notificacao.objects.values_list("utilizador", flat=True)) == {
        gestor_projeto.id,
        outra.id,
    }


def test_o_dashboard_mostra_os_alertas_a_equipa(
    como, cliente, gestor_projeto, sprint, pedido_aprovado, release
):
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=2)
    story = em_progresso_ha(5, pedido_aprovado, sprint)

    (alerta,) = como(gestor_projeto).get(METRICAS).data["alertas_atraso"]

    assert alerta["id"] == story.id
    assert alerta["dias"] == 5.0 and alerta["media_dias"] == 2.0
    assert alerta["release"] == "v1.1"
    assert como(cliente).get(METRICAS).data["alertas_atraso"] == []


def test_o_worker_verifica_os_atrasos_de_hora_a_hora(settings):
    from metricas.tasks import verificar_atrasos

    agendada = settings.CELERY_BEAT_SCHEDULE["verificar-atrasos"]
    assert agendada["task"] == verificar_atrasos.name
    assert agendada["schedule"] == 3600


def test_a_tarefa_do_worker_envia_os_avisos(gestor_projeto, sprint, pedido_aprovado, release):
    from metricas.tasks import verificar_atrasos

    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=1)
    em_progresso_ha(5, pedido_aprovado, sprint)

    verificar_atrasos.delay()

    assert Notificacao.objects.filter(utilizador=gestor_projeto).count() == 1


def test_dois_pedidos_ao_mesmo_tempo_nao_repetem_o_aviso(
    gestor_projeto, sprint, pedido_aprovado, release
):
    # O Dashboard (de 30 em 30 s) e o Worker podem ler a mesma story antes de o aviso ficar
    # registado: os dois têm a story com alerta_atraso_enviado=False.
    pedido_aprovado.release = release
    pedido_aprovado.save()
    concluida(sprint, 3, dias=1)
    story = em_progresso_ha(5, pedido_aprovado, sprint)
    copia = UserStory.objects.get(pk=story.pk)
    alerta = {"dias": 5.0, "media_dias": 1.0, "release": "v1.1"}

    metricas._avisar_atraso(story, alerta)
    metricas._avisar_atraso(copia, alerta)

    assert Notificacao.objects.filter(utilizador=gestor_projeto).count() == 1
