"""Sprint 5: comentários e @menções."""

from colaboracao.models import Notificacao

URL = "/api/v1/pedidos"


def comentar(api, pedido, texto):
    return api.post(f"{URL}/{pedido.id}/comentarios", {"texto": texto}, format="json")


def test_comentar_e_listar(como, cliente, gestor, pedido):
    assert comentar(como(gestor), pedido, "Vamos avaliar.").status_code == 201
    lista = como(cliente).get(f"{URL}/{pedido.id}/comentarios").data
    assert [(c["autor"], c["texto"]) for c in lista] == [("Tiago", "Vamos avaliar.")]


def test_comentario_vazio_devolve_400(como, cliente, pedido):
    assert comentar(como(cliente), pedido, "   ").status_code == 400


def test_mencao_avisa_o_mencionado_na_aplicacao_e_por_email(
    como, cliente, gestor, pedido, mailoutbox
):
    resposta = comentar(como(gestor), pedido, "@sofia podes dar mais detalhe?")
    assert resposta.data["mencionados"] == ["Sofia"]
    notificacao = Notificacao.objects.get(utilizador=cliente)
    assert "Tiago mencionou-te" in notificacao.mensagem and notificacao.pedido == pedido
    assert [m.to for m in mailoutbox] == [["sofia@exemplo.pt"]]


def test_ninguem_e_avisado_de_uma_mencao_a_si_proprio(como, gestor, pedido, mailoutbox):
    comentar(como(gestor), pedido, "Nota para mim: @tiago")
    assert Notificacao.objects.count() == 0 and mailoutbox == []


def test_mencao_a_quem_nao_existe_e_ignorada(como, gestor, pedido):
    resposta = comentar(como(gestor), pedido, "@ninguem olá, e @ tiago? e a@b.pt")
    assert resposta.status_code == 201 and resposta.data["mencionados"] == []
    assert Notificacao.objects.count() == 0


def test_varias_mencoes_e_pontuacao(como, gestor, cliente, outro_cliente, pedido):
    resposta = comentar(como(gestor), pedido, "@sofia, @joao. Obrigado!")
    assert sorted(resposta.data["mencionados"]) == ["João", "Sofia"]


def test_mencionaveis_lista_handles(como, cliente, gestor):
    lista = como(cliente).get("/api/v1/mencionaveis").data
    assert {"id": gestor.id, "nome": "Tiago", "handle": "tiago"} in lista


def test_comentar_exige_sessao(api, pedido):
    assert comentar(api, pedido, "olá").status_code == 401
