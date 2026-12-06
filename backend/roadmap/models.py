import secrets

from django.conf import settings
from django.db import models
from django.utils import timezone


class Release(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    data_prevista = models.DateField()
    data_publicacao = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "release"
        ordering = ["data_prevista", "id"]

    def __str__(self):
        return self.nome

    @property
    def publicada(self):
        return self.data_publicacao is not None

    def progresso(self):
        """EDS-13: parte das User Stories dos pedidos da Release que já estão concluídas (0 a 1).

        Uma Release publicada está completa; uma Release sem stories ainda não começou.
        """
        if self.publicada:
            return 1.0
        stories = [s for pedido in self.pedidos.all() for s in pedido.user_stories.all()]
        if not stories:
            return 0.0
        return sum(s.estado == "CONCLUIDO" for s in stories) / len(stories)


class Milestone(models.Model):
    release = models.ForeignKey(Release, on_delete=models.CASCADE, related_name="milestones")
    nome = models.CharField(max_length=100)
    data = models.DateField()

    class Meta:
        db_table = "milestone"
        ordering = ["data", "id"]

    def __str__(self):
        return self.nome


def novo_token():
    return secrets.token_urlsafe(24)


class LinkPartilhaQuerySet(models.QuerySet):
    def ativos(self):
        return self.filter(revogado_em__isnull=True)


class LinkPartilha(models.Model):
    """US 1.4: link só de leitura da Visão Executiva do roadmap, para quem não tem conta."""

    token = models.CharField(max_length=64, unique=True, default=novo_token)
    criado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="links_partilha"
    )
    data_criacao = models.DateTimeField(default=timezone.now)
    revogado_em = models.DateTimeField(null=True, blank=True)

    objects = LinkPartilhaQuerySet.as_manager()

    class Meta:
        db_table = "link_partilha"
        ordering = ["-data_criacao", "-id"]
        verbose_name_plural = "links de partilha"

    def __str__(self):
        return f"Link de {self.criado_por} ({self.data_criacao:%d/%m/%Y})"

    def revogar(self):
        self.revogado_em = timezone.now()
        self.save(update_fields=["revogado_em"])
