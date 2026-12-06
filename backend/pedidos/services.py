"""Serviços de domínio dos pedidos (EDS-10, camada 2).

Diagrama de Sequência 1: depois da submissão, o e-mail de confirmação vai para a fila do Worker
(Celery) e a IA faz a triagem (duplicados, categoria e sugestão de prioridade). Se a IA falhar,
o pedido segue para a triagem sem sugestões.
"""

from django.db import transaction
from django.db.models import Max

from colaboracao.models import Comentario
from colaboracao.services import por_na_fila
from contas.models import Perfil
from integracao_ia import adaptador
from priorizacao.models import Voto

from .models import (
    ESTADOS_VOTACAO_FECHADA,
    Categoria,
    EstadoPedido,
    Pedido,
    Tag,
    VersaoPedido,
)

MAX_TAGS = 8
TAMANHO_TAG = 30


class EdicaoNaoPermitida(Exception):
    """Um pedido terminado (Rejeitado ou Lançado) já não se edita."""


class FusaoInvalida(Exception):
    """A fusão de duplicados não cumpre as regras."""


def codigo(pedido):
    return f"F-{pedido.pk:03d}"


def e_autor_ou_gestor(utilizador, pedido):
    """Quem pode editar um pedido: o autor e o Gestor de Produto."""
    return utilizador.id == pedido.autor_id or utilizador.perfil == Perfil.GESTOR_PRODUTO


def pode_editar(utilizador, pedido):
    """O autor e o Gestor de Produto editam, enquanto o pedido não estiver terminado."""
    return pedido.aceita_votos and e_autor_ou_gestor(utilizador, pedido)


def aprovar(pedido):
    """Em Triagem → Aprovado; exige esforço e impacto (levanta TransicaoInvalida)."""
    pedido.aprovar()
    return pedido


def rejeitar(pedido, justificacao):
    """Em Triagem → Rejeitado; exige justificação (levanta TransicaoInvalida)."""
    pedido.rejeitar(justificacao)
    return pedido


def enviar_confirmacao(pedido: Pedido):
    """Caso de uso «include» Enviar confirmação por e-mail (EDS-12, Cliente)."""
    por_na_fila(
        f"Pedido recebido: {pedido.titulo}",
        (
            f"Olá {pedido.autor.nome},\n\n"
            f'Recebemos o teu pedido "{pedido.titulo}". Vais ser avisado por e-mail quando '
            "ficar Planeado, Em Desenvolvimento e Lançado.\n\nFeatureFlow"
        ),
        [pedido.autor.email],
    )


# --- etiquetas e versões ---------------------------------------------------------------------


def normalizar_tags(nomes):
    """Minúsculas, sem repetições nem vazias, no máximo MAX_TAGS."""
    vistas = []
    for nome in nomes or []:
        limpo = " ".join(str(nome).lower().split())[:TAMANHO_TAG]
        if limpo and limpo not in vistas:
            vistas.append(limpo)
    return vistas[:MAX_TAGS]


def definir_tags(pedido, nomes):
    pedido.tags.set([Tag.objects.get_or_create(nome=n)[0] for n in normalizar_tags(nomes)])


def registar_versao(pedido, autor):
    numero = (pedido.versoes.aggregate(m=Max("numero"))["m"] or 0) + 1
    return VersaoPedido.objects.create(
        pedido=pedido,
        numero=numero,
        titulo=pedido.titulo,
        problema=pedido.problema,
        categoria=pedido.categoria.nome if pedido.categoria_id else "",
        tags=", ".join(sorted(t.nome for t in pedido.tags.all())),
        autor=autor,
    )


def editar_pedido(pedido, utilizador, dados):
    """US 1.4: edita título, descrição, categoria e etiquetas; cada alteração gera uma versão."""
    if pedido.estado in ESTADOS_VOTACAO_FECHADA:
        raise EdicaoNaoPermitida(f"Um pedido {pedido.get_estado_display()} já não se edita.")
    tags = normalizar_tags(dados["tags"]) if "tags" in dados else None
    atuais = sorted(t.nome for t in pedido.tags.all())
    mudou = any(
        (
            "titulo" in dados and dados["titulo"] != pedido.titulo,
            "problema" in dados and dados["problema"] != pedido.problema,
            "categoria" in dados
            and (dados["categoria"] and dados["categoria"].pk) != pedido.categoria_id,
            tags is not None and sorted(tags) != atuais,
        )
    )
    if not mudou:
        return pedido
    with transaction.atomic():
        if not pedido.versoes.exists():  # pedidos anteriores ao histórico: guarda o original
            registar_versao(pedido, pedido.autor)
        for campo in ("titulo", "problema", "categoria"):
            if campo in dados:
                setattr(pedido, campo, dados[campo])
        pedido.save(update_fields=[c for c in ("titulo", "problema", "categoria") if c in dados])
        if tags is not None:
            definir_tags(pedido, tags)
        registar_versao(pedido, utilizador)
    return pedido


# --- triagem com IA -------------------------------------------------------------------------


def triar_com_ia(pedido):
    """Pede à IA duplicados, categoria e prioridade. Devolve `None` se a IA falhar."""
    existentes = list(
        Pedido.objects.exclude(pk=pedido.pk)
        .exclude(estado=EstadoPedido.REJEITADO)
        .order_by("-data_submissao")
        .values("id", "titulo", "problema")[:50]
    )
    categorias = list(Categoria.objects.values_list("nome", flat=True))
    sugestao = adaptador.triar(pedido.titulo, pedido.problema, existentes, categorias)
    if sugestao is None:
        return None
    titulos = {p["id"]: p["titulo"] for p in existentes}
    sugestao["duplicados"] = [{"id": i, "titulo": titulos[i]} for i in sugestao["duplicados"]]
    return sugestao


def processar_submissao(pedido: Pedido):
    enviar_confirmacao(pedido)
    registar_versao(pedido, pedido.autor)
    pedido.concluir_triagem(sugestoes=triar_com_ia(pedido))


def fundir(pedido, destino):
    """Triagem: o duplicado fica Rejeitado; votos, etiquetas e comentários passam para o destino."""
    if pedido.pk == destino.pk:
        raise FusaoInvalida("Um pedido não se funde consigo próprio.")
    if not destino.aceita_votos:
        raise FusaoInvalida(f"O pedido {codigo(destino)} já não aceita votos.")
    with transaction.atomic():
        for voto in list(Voto.objects.filter(pedido=pedido)):
            Voto.objects.get_or_create(utilizador_id=voto.utilizador_id, pedido=destino)
        Voto.objects.filter(pedido=pedido).delete()
        destino.tags.add(*pedido.tags.all())
        Comentario.objects.filter(pedido=pedido).update(pedido=destino)
        pedido.duplicado_de = destino
        pedido.save(update_fields=["duplicado_de"])
        pedido.rejeitar(f"Duplicado de {codigo(destino)}. Os votos foram transferidos.")
    return pedido
