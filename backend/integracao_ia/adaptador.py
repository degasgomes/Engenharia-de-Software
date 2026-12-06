"""Adaptador do serviço de IA (ADR-003 e ADR-009).

O resto do sistema só conhece `gerar_esboco`. Trocar de fornecedor é trocar este ficheiro.
A função nunca levanta exceções: devolve `None` quando a IA falha, e quem chama decide o
que fazer (o Diagrama de Sequência 2 prevê 2 tentativas e depois a alternativa sem IA).
"""

import json
import logging

from django.conf import settings

logger = logging.getLogger(__name__)

ESQUEMA_ESBOCO = {
    "type": "object",
    "properties": {
        "descricao": {
            "type": "string",
            "description": "User Story no formato: Como <papel>, eu preciso de <o quê>, "
            "para que <benefício>.",
        },
        "criterios": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "dado": {"type": "string"},
                    "quando": {"type": "string"},
                    "entao": {"type": "string"},
                },
                "required": ["dado", "quando", "entao"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["descricao", "criterios"],
    "additionalProperties": False,
}

INSTRUCOES = (
    "És um analista de requisitos de uma equipa de produto. A partir de um pedido de "
    "funcionalidade feito por um cliente, escreve o esboço de uma User Story em português de "
    "Portugal, para o Gestor de Produto rever. A descrição segue o formato "
    '"Como <papel>, eu preciso de <o quê>, para que <benefício>." Junta 2 a 4 critérios de '
    "aceitação no formato Dado/Quando/Então, cada um verificável por um teste. Usa só o que "
    "está no pedido; não inventes requisitos que o cliente não pediu."
)


def _esboco_valido(dados):
    if not isinstance(dados, dict) or not str(dados.get("descricao", "")).strip():
        return None
    criterios = [
        {campo: str(c[campo]).strip() for campo in ("dado", "quando", "entao")}
        for c in dados.get("criterios") or []
        if all(str(c.get(campo, "")).strip() for campo in ("dado", "quando", "entao"))
    ]
    return {"descricao": dados["descricao"].strip(), "criterios": criterios}


def _gerar_falso(titulo, problema, anexos):
    """Esboço fixo, sem rede e sem custo: testes, CI e demonstrações sem chave."""
    return {
        "descricao": (
            f"Como cliente, eu preciso de {titulo[0].lower()}{titulo[1:]}, "
            "para que o problema descrito no pedido fique resolvido."
        ),
        "criterios": [
            {
                "dado": "que tenho sessão iniciada",
                "quando": f"uso a funcionalidade «{titulo}»",
                "entao": "o resultado aparece sem erros",
            }
        ],
    }


def _gerar_anthropic(titulo, problema, anexos):
    import anthropic

    cliente = anthropic.Anthropic(
        api_key=settings.ANTHROPIC_API_KEY,
        timeout=settings.IA_TIMEOUT_SEGUNDOS,
        # As tentativas são contadas por quem chama (no máximo 2, Diagrama de Sequência 2).
        max_retries=0,
    )
    pedido = f"Título: {titulo}\n\nProblema que resolve: {problema}"
    if anexos:
        pedido += "\n\nAnexos: " + ", ".join(anexos)
    try:
        resposta = cliente.beta.messages.create(
            model=settings.IA_MODELO,
            max_tokens=16000,
            system=INSTRUCOES,
            messages=[{"role": "user", "content": pedido}],
            output_config={
                "effort": "low",
                "format": {"type": "json_schema", "schema": ESQUEMA_ESBOCO},
            },
            # Se o modelo recusar o pedido, a API repete-o noutro modelo na mesma chamada.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.APITimeoutError:
        logger.warning("A IA não respondeu em %s s.", settings.IA_TIMEOUT_SEGUNDOS)
        return None
    except anthropic.APIConnectionError:
        logger.warning("Sem ligação ao serviço de IA.")
        return None
    except anthropic.APIStatusError as erro:
        logger.warning("O serviço de IA respondeu %s.", erro.status_code)
        return None

    if resposta.stop_reason != "end_turn":  # refusal, max_tokens, …
        logger.warning("A IA parou com stop_reason=%s.", resposta.stop_reason)
        return None
    texto = next((b.text for b in resposta.content if b.type == "text"), "")
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        logger.warning("A IA devolveu um formato inválido.")
        return None


ADAPTADORES = {"falso": _gerar_falso, "anthropic": _gerar_anthropic}


def gerar_esboco(titulo, problema, anexos=()):
    """Devolve `{"descricao": str, "criterios": [{"dado", "quando", "entao"}]}` ou `None`."""
    gerar = ADAPTADORES[settings.IA_ADAPTADOR]
    return _esboco_valido(gerar(titulo, problema, list(anexos)))


# --- Triagem: duplicados, categoria e sugestão de prioridade (Sprint 5) -------------------------
#
# A IA só sugere: o Gestor de Produto decide. Se falhar, o pedido segue para a triagem sem
# sugestões (o caso "timeout ou erro da IA" do Diagrama de Sequência 1).

ESQUEMA_TRIAGEM = {
    "type": "object",
    "properties": {
        "duplicados": {
            "type": "array",
            "items": {"type": "integer"},
            "description": "Ids dos pedidos existentes que pedem o mesmo que o novo pedido.",
        },
        "categoria": {"type": "string", "description": "Uma das categorias da lista, ou vazio."},
        "impacto": {"type": "integer", "description": "Impacto sugerido, de 1 a 5."},
        "esforco": {"type": "integer", "description": "Esforço sugerido, de 1 a 5."},
        "justificacao": {"type": "string", "description": "Uma frase a explicar a sugestão."},
    },
    "required": ["duplicados", "categoria", "impacto", "esforco", "justificacao"],
    "additionalProperties": False,
}

INSTRUCOES_TRIAGEM = (
    "És um analista de produto. Recebes um pedido novo de funcionalidade, a lista dos pedidos "
    "que já existem e a lista de categorias. Indica quais dos pedidos existentes são duplicados "
    "do novo (só os que pedem o mesmo), a categoria mais adequada e uma estimativa de impacto e "
    "de esforço, de 1 (muito baixo) a 5 (muito alto), com uma frase de justificação em português "
    "de Portugal. Usa só o que está nos textos."
)

PALAVRAS_URGENTES = ("erro", "falha", "bloque", "segurança", "perda", "não consigo", "nao consigo")


def _palavras(texto):
    import re
    import unicodedata

    base = unicodedata.normalize("NFD", texto.lower())
    base = "".join(c for c in base if unicodedata.category(c) != "Mn")
    return {p for p in re.split(r"\W+", base) if len(p) >= 4}


def _triar_falso(titulo, problema, existentes, categorias):
    """Sugestão determinística, sem rede e sem custo: testes, CI e demonstrações sem chave."""
    novas = _palavras(f"{titulo} {problema}")
    duplicados = []
    for pedido in existentes:
        comuns = novas & _palavras(f"{pedido['titulo']} {pedido['problema']}")
        if len(comuns) >= 3:
            duplicados.append((len(comuns), pedido["id"]))
    texto = f"{titulo} {problema}".lower()
    urgente = any(p in texto for p in PALAVRAS_URGENTES)
    esforco = 2 if len(problema) < 120 else 3 if len(problema) < 300 else 4
    return {
        "duplicados": [i for _, i in sorted(duplicados, reverse=True)[:3]],
        "categoria": "",
        "impacto": 4 if urgente else 3,
        "esforco": esforco,
        "justificacao": (
            "Estimativa automática de demonstração: "
            + ("o texto descreve um erro ou bloqueio" if urgente else "impacto médio")
            + f" e uma descrição de {len(problema)} caracteres."
        ),
    }


def _triar_anthropic(titulo, problema, existentes, categorias):
    import anthropic

    cliente = anthropic.Anthropic(
        api_key=settings.ANTHROPIC_API_KEY, timeout=settings.IA_TIMEOUT_SEGUNDOS, max_retries=0
    )
    lista = "\n".join(f"- id {p['id']}: {p['titulo']} — {p['problema'][:200]}" for p in existentes)
    pedido = (
        f"Pedido novo\nTítulo: {titulo}\nProblema: {problema}\n\n"
        f"Pedidos existentes:\n{lista or '(nenhum)'}\n\nCategorias: {', '.join(categorias)}"
    )
    try:
        resposta = cliente.beta.messages.create(
            model=settings.IA_MODELO,
            max_tokens=16000,
            system=INSTRUCOES_TRIAGEM,
            messages=[{"role": "user", "content": pedido}],
            output_config={
                "effort": "low",
                "format": {"type": "json_schema", "schema": ESQUEMA_TRIAGEM},
            },
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.APIError as erro:
        logger.warning("Triagem com IA falhou: %s", erro)
        return None
    if resposta.stop_reason != "end_turn":
        logger.warning("A IA parou a triagem com stop_reason=%s.", resposta.stop_reason)
        return None
    texto = next((b.text for b in resposta.content if b.type == "text"), "")
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        logger.warning("A triagem da IA devolveu um formato inválido.")
        return None


def _triagem_valida(dados, existentes, categorias):
    if not isinstance(dados, dict):
        return None
    try:
        impacto, esforco = int(dados["impacto"]), int(dados["esforco"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (1 <= impacto <= 5 and 1 <= esforco <= 5):
        return None
    ids = {p["id"] for p in existentes}
    duplicados = [i for i in dados.get("duplicados") or [] if isinstance(i, int) and i in ids]
    categoria = dados.get("categoria") if dados.get("categoria") in categorias else ""
    return {
        "duplicados": duplicados,
        "categoria": categoria,
        "impacto": impacto,
        "esforco": esforco,
        "justificacao": str(dados.get("justificacao", "")).strip(),
    }


TRIADORES = {"falso": _triar_falso, "anthropic": _triar_anthropic}


def triar(titulo, problema, existentes=(), categorias=()):
    """Devolve a sugestão de triagem (ver ESQUEMA_TRIAGEM) ou `None` se a IA falhar."""
    existentes, categorias = list(existentes), list(categorias)
    dados = TRIADORES[settings.IA_ADAPTADOR](titulo, problema, existentes, categorias)
    return _triagem_valida(dados, existentes, categorias)
