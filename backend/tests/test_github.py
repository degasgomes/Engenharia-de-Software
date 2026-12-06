"""Sprint 5: o webhook do GitHub liga commits e pull requests aos pedidos e às stories."""

import hashlib
import hmac
import json

import pytest

from integracao_github.models import LigacaoGithub

URL = "/api/v1/github/webhook"
SEGREDO = "segredo-de-teste"


@pytest.fixture(autouse=True)
def segredo(settings):
    settings.GITHUB_WEBHOOK_SECRET = SEGREDO


def enviar(api, carga, evento="push", segredo=SEGREDO):
    corpo = json.dumps(carga).encode()
    assinatura = "sha256=" + hmac.new(segredo.encode(), corpo, hashlib.sha256).hexdigest()
    return api.post(
        URL,
        data=corpo,
        content_type="application/json",
        HTTP_X_HUB_SIGNATURE_256=assinatura,
        HTTP_X_GITHUB_EVENT=evento,
    )


@pytest.fixture
def cliente_http():
    from django.test import Client

    return Client()


def commit(mensagem, sha="a1b2c3d4e5f6"):
    return {
        "id": sha,
        "message": mensagem,
        "url": f"https://github.com/x/y/commit/{sha}",
        "author": {"name": "Rui"},
        "timestamp": "2026-12-01T10:00:00+00:00",
    }


def test_sem_segredo_o_webhook_esta_desligado(cliente_http, settings):
    settings.GITHUB_WEBHOOK_SECRET = ""
    assert enviar(cliente_http, {}, segredo="").status_code == 503


def test_assinatura_invalida_e_recusada(cliente_http, db):
    resposta = enviar(cliente_http, {"commits": []}, segredo="outro-segredo")
    assert resposta.status_code == 403
    assert LigacaoGithub.objects.count() == 0


def test_ping(cliente_http):
    resposta = enviar(cliente_http, {"zen": "x"}, evento="ping")
    assert resposta.status_code == 200 and resposta.json() == {"detail": "pong"}


def test_push_liga_o_commit_a_story_e_ao_pedido(cliente_http, story):
    carga = {"commits": [commit(f"US-{story.id:03d} e F-{story.pedido_id:03d}: exportar")]}
    resposta = enviar(cliente_http, carga)
    assert resposta.status_code == 200 and resposta.json() == {"ligacoes": 2}
    na_story = LigacaoGithub.objects.get(user_story=story)
    assert (na_story.tipo, na_story.referencia, na_story.autor) == ("COMMIT", "a1b2c3d", "Rui")
    assert LigacaoGithub.objects.filter(pedido=story.pedido).count() == 1


def test_o_mesmo_commit_nao_se_liga_duas_vezes(cliente_http, story):
    carga = {"commits": [commit(f"US-{story.id}: exportar")]}
    enviar(cliente_http, carga)
    assert enviar(cliente_http, carga).json() == {"ligacoes": 0}
    assert LigacaoGithub.objects.count() == 1


def test_codigos_que_nao_existem_sao_ignorados(cliente_http, story):
    resposta = enviar(cliente_http, {"commits": [commit("US-999 F-999 sem destino")]})
    assert resposta.json() == {"ligacoes": 0}


def test_pull_request_liga_pelo_titulo_ou_corpo(cliente_http, story):
    carga = {
        "pull_request": {
            "number": 7,
            "title": "Exportação",
            "body": f"Fecha US-{story.id:03d}",
            "html_url": "https://github.com/x/y/pull/7",
            "user": {"login": "rui"},
        }
    }
    assert enviar(cliente_http, carga, evento="pull_request").json() == {"ligacoes": 1}
    ligacao = LigacaoGithub.objects.get()
    assert (ligacao.tipo, ligacao.referencia) == ("PR", "#7")


def test_evento_desconhecido_e_ignorado(cliente_http):
    assert enviar(cliente_http, {}, evento="star").status_code == 202


def test_a_rastreabilidade_do_pedido_mostra_as_ligacoes(como, cliente, cliente_http, story):
    enviar(cliente_http, {"commits": [commit(f"US-{story.id}: x", "1111111aaaa")]})
    enviar(cliente_http, {"commits": [commit(f"F-{story.pedido_id}: y", "2222222bbbb")]})
    dados = como(cliente).get(f"/api/v1/pedidos/{story.pedido_id}").data
    assert sorted(item["referencia"] for item in dados["ligacoes_github"]) == ["1111111", "2222222"]
