"""Deployment: com DJANGO_DEBUG=0 as definições são seguras (sem valores de desenvolvimento)."""

import json
import os
import subprocess
import sys
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile

PASTA_BACKEND = Path(__file__).resolve().parent.parent

LER_DEFINICOES = """
import json
CAMPOS_BD = ("ENGINE", "NAME", "USER", "PASSWORD", "HOST", "PORT")
from config import settings as s
print(json.dumps(default=str, obj={
    "debug": s.DEBUG,
    "cookies_seguros": s.SESSION_COOKIE_SECURE and s.CSRF_COOKIE_SECURE,
    "proxy_https": s.SECURE_PROXY_SSL_HEADER,
    "whitenoise": "whitenoise.middleware.WhiteNoiseMiddleware" in s.MIDDLEWARE,
    "static_root": str(s.STATIC_ROOT),
    "csrf_origens": s.CSRF_TRUSTED_ORIGINS,
    "hosts": s.ALLOWED_HOSTS,
    "bd": {k: s.DATABASES["default"].get(k) for k in CAMPOS_BD},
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


def test_no_render_o_dominio_publico_e_aceite():
    resultado = definicoes(RENDER_EXTERNAL_HOSTNAME="featureflow-eds-api.onrender.com")
    assert resultado.returncode == 0, resultado.stderr
    assert "featureflow-eds-api.onrender.com" in json.loads(resultado.stdout)["hosts"]


def test_os_anexos_sao_servidos_sem_debug(settings, como, cliente):
    """Os testes correm com DEBUG=False, como a produção: o anexo tem de abrir na mesma."""
    assert settings.DEBUG is False
    anexo = SimpleUploadedFile("ecra.png", b"conteudo-do-anexo", content_type="image/png")
    resposta = como(cliente).post(
        "/api/v1/pedidos",
        {"titulo": "Modo escuro", "problema": "Cansa a vista.", "anexo": anexo},
        format="multipart",
    )
    url = resposta.data["anexos"][0]["url"]
    caminho = url.split("testserver", 1)[-1]
    ficheiro = como(cliente).get(caminho)
    assert ficheiro.status_code == 200
    assert b"".join(ficheiro.streaming_content) == b"conteudo-do-anexo"


def test_database_url_configura_o_postgresql():
    resultado = definicoes(
        DATABASE_URL="postgresql://ff_user:p%40ss@dpg-abc.frankfurt-postgres.render.com:5432/ff_db"
    )
    assert resultado.returncode == 0, resultado.stderr
    assert json.loads(resultado.stdout)["bd"] == {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "ff_db",
        "USER": "ff_user",
        "PASSWORD": "p@ss",
        "HOST": "dpg-abc.frankfurt-postgres.render.com",
        "PORT": "5432",
    }
