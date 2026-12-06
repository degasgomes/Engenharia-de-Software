from django.conf import settings
from django.db import models
from django.utils import timezone


class Notificacao(models.Model):
    utilizador = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notificacoes"
    )
    pedido = models.ForeignKey(
        "pedidos.Pedido",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notificacoes",
    )
    mensagem = models.TextField()
    lida = models.BooleanField(default=False)
    data = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "notificacao"
        ordering = ["-data", "-id"]
        verbose_name_plural = "notificações"

    def __str__(self):
        return self.mensagem


class Comentario(models.Model):
    """US 2.4: discussão no pedido. Uma @menção avisa o utilizador mencionado."""

    pedido = models.ForeignKey(
        "pedidos.Pedido", on_delete=models.CASCADE, related_name="comentarios"
    )
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comentarios"
    )
    texto = models.TextField()
    data = models.DateTimeField(default=timezone.now)
    mencionados = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="mencoes", db_table="comentario_mencao"
    )

    class Meta:
        db_table = "comentario"
        ordering = ["data", "id"]

    def __str__(self):
        return self.texto[:60]
