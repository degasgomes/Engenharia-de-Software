from django.db import models
from django.utils import timezone


class TipoLigacao(models.TextChoices):
    COMMIT = "COMMIT", "Commit"
    PULL_REQUEST = "PR", "Pull request"


class LigacaoGithub(models.Model):
    """US 3.2: um commit ou pull request do GitHub ligado a um pedido ou a uma User Story.

    A ligação nasce quando a mensagem menciona o código (`F-012` ou `US-007`).
    """

    pedido = models.ForeignKey(
        "pedidos.Pedido",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="ligacoes_github",
    )
    user_story = models.ForeignKey(
        "requisitos.UserStory",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="ligacoes_github",
    )
    tipo = models.CharField(max_length=10, choices=TipoLigacao.choices)
    referencia = models.CharField(max_length=60)
    mensagem = models.TextField()
    autor = models.CharField(max_length=100, blank=True, default="")
    url = models.URLField(max_length=500, blank=True, default="")
    data = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "ligacao_github"
        ordering = ["-data", "-id"]
        verbose_name_plural = "ligações GitHub"

    def __str__(self):
        return f"{self.get_tipo_display()} {self.referencia}"
