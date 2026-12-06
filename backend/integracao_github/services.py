"""Ligação entre o GitHub e os pedidos: o webhook lê commits e pull requests (US 3.2)."""

import hashlib
import hmac
import re

from django.utils.dateparse import parse_datetime

from pedidos.models import Pedido
from requisitos.models import UserStory

from .models import LigacaoGithub, TipoLigacao

PADRAO_STORY = re.compile(r"\bUS-(\d+)\b", re.IGNORECASE)
PADRAO_PEDIDO = re.compile(r"\bF-(\d+)\b", re.IGNORECASE)


def assinatura_valida(corpo: bytes, cabecalho: str, segredo: str) -> bool:
    """O GitHub assina o corpo com HMAC SHA-256 no cabeçalho X-Hub-Signature-256."""
    esperada = "sha256=" + hmac.new(segredo.encode(), corpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperada, cabecalho or "")


def ligar(tipo, referencia, texto, autor="", url="", data=None):
    """Cria uma ligação por cada pedido e por cada story mencionados em `texto`."""
    dados = {"mensagem": texto.strip(), "autor": autor, "url": url}
    if data:
        dados["data"] = data
    criadas = 0
    for numero in {int(n) for n in PADRAO_STORY.findall(texto)}:
        story = UserStory.objects.filter(pk=numero).first()
        if story:
            _, nova = LigacaoGithub.objects.get_or_create(
                tipo=tipo, referencia=referencia, user_story=story, pedido=None, defaults=dados
            )
            criadas += nova
    for numero in {int(n) for n in PADRAO_PEDIDO.findall(texto)}:
        pedido = Pedido.objects.filter(pk=numero).first()
        if pedido:
            _, nova = LigacaoGithub.objects.get_or_create(
                tipo=tipo, referencia=referencia, pedido=pedido, user_story=None, defaults=dados
            )
            criadas += nova
    return criadas


def registar_push(carga) -> int:
    return sum(
        ligar(
            TipoLigacao.COMMIT,
            commit["id"][:7],
            commit.get("message", ""),
            autor=commit.get("author", {}).get("name", ""),
            url=commit.get("url", ""),
            data=parse_datetime(commit.get("timestamp", "") or ""),
        )
        for commit in carga.get("commits", [])
    )


def registar_pull_request(carga) -> int:
    pr = carga.get("pull_request", {})
    return ligar(
        TipoLigacao.PULL_REQUEST,
        f"#{pr.get('number', '')}",
        f"{pr.get('title', '')}\n{pr.get('body') or ''}",
        autor=pr.get("user", {}).get("login", ""),
        url=pr.get("html_url", ""),
    )
