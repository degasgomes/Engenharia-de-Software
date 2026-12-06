from rest_framework import serializers

from .models import Comentario, Notificacao


class NotificacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacao
        fields = ["id", "mensagem", "lida", "data", "pedido"]
        read_only_fields = ["id", "mensagem", "data", "pedido"]


class ComentarioSerializer(serializers.ModelSerializer):
    autor = serializers.CharField(source="autor.nome", read_only=True)
    mencionados = serializers.SerializerMethodField()

    def get_mencionados(self, comentario) -> list:
        return [u.nome for u in comentario.mencionados.all()]

    class Meta:
        model = Comentario
        fields = ["id", "autor", "autor_id", "texto", "data", "mencionados"]
        read_only_fields = ["id", "autor", "autor_id", "data", "mencionados"]

    def validate_texto(self, valor):
        if not valor.strip():
            raise serializers.ValidationError("O comentário não pode estar vazio.")
        return valor.strip()
