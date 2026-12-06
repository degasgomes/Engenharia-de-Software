"""Sprint 5: etiquetas, edição com versões, histórico de estados, triagem com IA e duplicados."""

import pytest

from colaboracao import services as colaboracao
from colaboracao.models import Comentario
from integracao_ia import adaptador
from pedidos import services
from pedidos.models import EstadoPedido, Pedido
from priorizacao.models import Voto

URL = "/api/v1/pedidos"


def submeter(api, **extra):
    dados = {"titulo": "Exportar PDF", "problema": "Preciso de relatórios em PDF.", **extra}
    resposta = api.post(URL, dados, format="json")
    assert resposta.status_code == 201, resposta.data
    return resposta


# --- etiquetas -------------------------------------------------------------------------------


def test_etiquetas_sao_normalizadas(como, cliente):
    resposta = submeter(como(cliente), tags=["  Relatórios ", "relatórios", "PDF", ""])
    assert resposta.data["tags"] == ["pdf", "relatórios"]


def test_etiquetas_limitadas_a_oito(como, cliente):
    resposta = submeter(como(cliente), tags=[f"t{i}" for i in range(20)])
    assert len(resposta.data["tags"]) == 8


# --- versões ---------------------------------------------------------------------------------


def test_a_submissao_cria_a_versao_1(como, cliente):
    pedido_id = submeter(como(cliente)).data["id"]
    versoes = como(cliente).get(f"{URL}/{pedido_id}/versoes").data
    assert [(v["numero"], v["titulo"], v["autor"]) for v in versoes] == [
        (1, "Exportar PDF", "Sofia")
    ]


def test_editar_cria_uma_nova_versao(como, cliente):
    api = como(cliente)
    pedido_id = submeter(api).data["id"]
    resposta = api.patch(
        f"{URL}/{pedido_id}/editar", {"titulo": "Exportar PDF e Excel", "tags": ["excel"]}
    )
    assert resposta.status_code == 200
    assert resposta.data["titulo"] == "Exportar PDF e Excel"
    assert resposta.data["tags"] == ["excel"]
    versoes = api.get(f"{URL}/{pedido_id}/versoes").data
    assert [v["numero"] for v in versoes] == [1, 2]
    assert versoes[0]["titulo"] == "Exportar PDF" and versoes[1]["tags"] == "excel"


def test_editar_sem_alterar_nada_nao_cria_versao(como, cliente):
    api = como(cliente)
    pedido_id = submeter(api).data["id"]
    api.patch(f"{URL}/{pedido_id}/editar", {"titulo": "Exportar PDF"})
    assert len(api.get(f"{URL}/{pedido_id}/versoes").data) == 1


def test_pedido_antigo_sem_historico_guarda_o_original(como, cliente, pedido):
    como(cliente).patch(f"{URL}/{pedido.id}/editar", {"titulo": "Novo título"})
    versoes = como(cliente).get(f"{URL}/{pedido.id}/versoes").data
    assert [(v["numero"], v["titulo"]) for v in versoes] == [
        (1, "Exportar relatórios"),
        (2, "Novo título"),
    ]


def test_so_o_autor_ou_o_gestor_edita(como, cliente, outro_cliente, gestor, pedido):
    assert (
        como(outro_cliente).patch(f"{URL}/{pedido.id}/editar", {"titulo": "X"}).status_code == 403
    )
    assert (
        como(gestor).patch(f"{URL}/{pedido.id}/editar", {"titulo": "Do gestor"}).status_code == 200
    )
    assert como(cliente).get(f"{URL}/{pedido.id}").data["pode_editar"] is True
    assert como(outro_cliente).get(f"{URL}/{pedido.id}").data["pode_editar"] is False


@pytest.mark.parametrize("estado", [EstadoPedido.REJEITADO, EstadoPedido.LANCADO])
def test_pedido_terminado_nao_se_edita(como, cliente, pedido, estado):
    Pedido.objects.filter(pk=pedido.pk).update(estado=estado)
    resposta = como(cliente).patch(f"{URL}/{pedido.id}/editar", {"titulo": "Tarde demais"})
    assert resposta.status_code == 400


def test_edicao_com_titulo_vazio_devolve_400(como, cliente, pedido):
    assert como(cliente).patch(f"{URL}/{pedido.id}/editar", {"titulo": "  "}).status_code == 400


# --- histórico de estados --------------------------------------------------------------------


def test_historico_regista_cada_transicao(como, gestor, cliente):
    pedido_id = submeter(como(cliente)).data["id"]
    api = como(gestor)
    api.patch(f"{URL}/{pedido_id}", {"esforco": 2, "impacto": 4})
    api.post(f"{URL}/{pedido_id}/aprovar")
    historico = api.get(f"{URL}/{pedido_id}/historico").data
    assert [(t["de"], t["para"]) for t in historico] == [
        ("SUBMETIDO", "EM_TRIAGEM"),
        ("EM_TRIAGEM", "APROVADO"),
    ]


# --- triagem com IA --------------------------------------------------------------------------


def test_triagem_sugere_prioridade_so_ao_gestor(como, cliente, gestor):
    pedido_id = submeter(como(cliente)).data["id"]
    sugestao = como(gestor).get(f"{URL}/{pedido_id}").data["sugestoes_ia"]
    assert 1 <= sugestao["impacto"] <= 5 and 1 <= sugestao["esforco"] <= 5
    assert sugestao["justificacao"]
    assert como(cliente).get(f"{URL}/{pedido_id}").data["sugestoes_ia"] is None


def test_triagem_deteta_pedidos_duplicados(como, cliente, outro_cliente, gestor):
    original = submeter(
        como(cliente),
        titulo="Exportar relatórios em PDF",
        problema="Precisamos de exportar os relatórios mensais em PDF para enviar à direção.",
    ).data["id"]
    repetido = submeter(
        como(outro_cliente),
        titulo="Relatórios mensais em PDF",
        problema="Queremos exportar os relatórios mensais para PDF e enviar à direção.",
    ).data["id"]
    sugestao = como(gestor).get(f"{URL}/{repetido}").data["sugestoes_ia"]
    assert [d["id"] for d in sugestao["duplicados"]] == [original]


def test_se_a_ia_falhar_o_pedido_segue_sem_sugestoes(como, cliente, gestor, monkeypatch):
    monkeypatch.setattr("pedidos.services.adaptador.triar", lambda *a, **k: None)
    resposta = submeter(como(cliente))
    assert resposta.data["estado"] == EstadoPedido.EM_TRIAGEM
    assert como(gestor).get(f"{URL}/{resposta.data['id']}").data["sugestoes_ia"] is None


@pytest.mark.parametrize(
    "dados",
    [
        None,
        {"impacto": 9, "esforco": 2},
        {"impacto": "x", "esforco": 2},
        {"esforco": 2},
    ],
)
def test_triagem_invalida_e_ignorada(dados):
    assert adaptador._triagem_valida(dados, [], []) is None


def test_triagem_filtra_ids_e_categorias_inventados():
    dados = {
        "duplicados": [1, 99, "x"],
        "categoria": "Inventada",
        "impacto": 3,
        "esforco": 2,
        "justificacao": " ok ",
    }
    limpa = adaptador._triagem_valida(dados, [{"id": 1}], ["Relatórios"])
    assert limpa == {
        "duplicados": [1],
        "categoria": "",
        "impacto": 3,
        "esforco": 2,
        "justificacao": "ok",
    }


# --- fundir duplicados -----------------------------------------------------------------------


@pytest.fixture
def par(cliente, outro_cliente):
    destino = Pedido.objects.create(
        autor=cliente, titulo="Original", problema="p", estado=EstadoPedido.EM_TRIAGEM
    )
    duplicado = Pedido.objects.create(
        autor=outro_cliente, titulo="Repetido", problema="p", estado=EstadoPedido.EM_TRIAGEM
    )
    return destino, duplicado


def test_fundir_rejeita_o_duplicado_e_passa_os_votos(como, gestor, cliente, outro_cliente, par):
    destino, duplicado = par
    Voto.objects.create(utilizador=cliente, pedido=destino)
    Voto.objects.create(utilizador=cliente, pedido=duplicado)  # já votou nos dois
    Voto.objects.create(utilizador=outro_cliente, pedido=duplicado)
    resposta = como(gestor).post(f"{URL}/{duplicado.id}/fundir", {"destino": destino.id})
    assert resposta.status_code == 200
    assert resposta.data["estado"] == EstadoPedido.REJEITADO
    assert resposta.data["duplicado_de"] == destino.id
    assert f"F-{destino.id:03d}" in resposta.data["justificacao_rejeicao"]
    assert Voto.objects.filter(pedido=destino).count() == 2
    assert Voto.objects.filter(pedido=duplicado).count() == 0


def test_so_o_gestor_de_produto_funde(como, cliente, par):
    destino, duplicado = par
    assert (
        como(cliente).post(f"{URL}/{duplicado.id}/fundir", {"destino": destino.id}).status_code
        == 403
    )


def test_nao_se_funde_um_pedido_consigo_proprio(como, gestor, par):
    destino, _ = par
    assert (
        como(gestor).post(f"{URL}/{destino.id}/fundir", {"destino": destino.id}).status_code == 400
    )


def test_nao_se_funde_para_um_pedido_fechado(como, gestor, par):
    destino, duplicado = par
    Pedido.objects.filter(pk=destino.pk).update(estado=EstadoPedido.LANCADO)
    resposta = como(gestor).post(f"{URL}/{duplicado.id}/fundir", {"destino": destino.id})
    assert resposta.status_code == 400
    duplicado.refresh_from_db()
    assert duplicado.estado == EstadoPedido.EM_TRIAGEM


def test_so_se_funde_um_pedido_em_triagem(como, gestor, par):
    destino, duplicado = par
    Pedido.objects.filter(pk=duplicado.pk).update(estado=EstadoPedido.APROVADO)
    resposta = como(gestor).post(f"{URL}/{duplicado.id}/fundir", {"destino": destino.id})
    assert resposta.status_code == 400


def test_fundir_passa_as_etiquetas_para_o_destino(como, gestor, par):
    destino, duplicado = par
    services.definir_tags(destino, ["exportação"])
    services.definir_tags(duplicado, ["exportação", "pdf"])
    como(gestor).post(f"{URL}/{duplicado.id}/fundir", {"destino": destino.id})
    assert sorted(t.nome for t in destino.tags.all()) == ["exportação", "pdf"]


def test_fundir_passa_os_comentarios_para_o_destino(como, gestor, outro_cliente, par):
    destino, duplicado = par
    colaboracao.comentar(duplicado, outro_cliente, "Também preciso disto.")
    como(gestor).post(f"{URL}/{duplicado.id}/fundir", {"destino": destino.id})
    assert [c.texto for c in Comentario.objects.filter(pedido=destino)] == ["Também preciso disto."]
