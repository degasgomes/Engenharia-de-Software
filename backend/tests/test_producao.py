"""Deployment: com DJANGO_DEBUG=0 as definições são seguras (sem valores de desenvolvimento)."""

import json
import os
import subprocess
import sys
from pathlib import Path

PASTA_BACKEND = Path(__file__).resolve().parent.parent

LER_DEFINICOES = """
import json
from config import settings as s
print(json.dumps({
    "debug": s.DEBUG,
    "cookies_seguros": s.SESSION_COOKIE_SECURE and s.CSRF_COOKIE_SECURE,
    "proxy_https": s.SECURE_PROXY_SSL_HEADER,
    "whitenoise": "whitenoise.middleware.WhiteNoiseMiddleware" in s.MIDDLEWARE,
    "static_root": str(s.STATIC_ROOT),
    "csrf_origens": s.CSRF_TRUSTED_ORIGINS,
}))
"""


def definicoes(**ambiente):
    env = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    env.update(ambiente)
    return subprocess.run(
        [sys.executable, "-c", LER_DEFINICOES],
        cwd=PASTA_BACKEND,
        env=env,
        capture_output=True,
        text=True,
    )


def test_em_producao_a_chave_secreta_e_obrigatoria():
    resultado = definicoes(DJANGO_DEBUG="0")
    assert resultado.returncode != 0
    assert "DJANGO_SECRET_KEY" in resultado.stderr


def test_em_producao_os_cookies_so_vao_por_https():
    resultado = definicoes(
        DJANGO_DEBUG="0",
        DJANGO_SECRET_KEY="chave-de-teste-com-tamanho-suficiente-para-producao",
        DJANGO_CSRF_TRUSTED_ORIGINS="https://featureflow.exemplo.pt",
    )
    assert resultado.returncode == 0, resultado.stderr
    dados = json.loads(resultado.stdout)
    assert dados["debug"] is False
    assert dados["cookies_seguros"] is True
    assert dados["proxy_https"] == ["HTTP_X_FORWARDED_PROTO", "https"]
    assert dados["whitenoise"] is True
    assert dados["static_root"].endswith("staticfiles")
    assert dados["csrf_origens"] == ["https://featureflow.exemplo.pt"]


def test_em_desenvolvimento_funciona_sem_configurar_nada():
    resultado = definicoes()
    assert resultado.returncode == 0, resultado.stderr
    dados = json.loads(resultado.stdout)
    assert dados["debug"] is True and dados["cookies_seguros"] is False
