from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Equipa, Perfil, Utilizador


class UtilizadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilizador
        fields = ["id", "nome", "email", "perfil"]
        read_only_fields = fields


class PerfilSerializer(serializers.ModelSerializer):
    """O próprio utilizador só muda o nome; o e-mail e o perfil são geridos no admin."""

    class Meta:
        model = Utilizador
        fields = ["id", "nome", "email", "perfil"]
        read_only_fields = ["id", "email", "perfil"]

    def validate_nome(self, nome):
        nome = nome.strip()
        if not nome:
            raise serializers.ValidationError("O nome não pode ficar vazio.")
        return nome


class PalavraPasseSerializer(serializers.Serializer):
    atual = serializers.CharField()
    nova = serializers.CharField(validators=[validate_password])

    def validate_atual(self, atual):
        if not self.context["request"].user.check_password(atual):
            raise serializers.ValidationError("A palavra-passe atual não está certa.")
        return atual


class RegistoSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = Utilizador
        fields = ["id", "nome", "email", "password", "perfil"]
        # O registo público cria sempre um Cliente; os outros perfis são atribuídos no admin.
        read_only_fields = ["id", "perfil"]

    def create(self, validated_data):
        return Utilizador.objects.create_user(**validated_data)


class EquipaSerializer(serializers.ModelSerializer):
    membros = UtilizadorSerializer(many=True, read_only=True)

    class Meta:
        model = Equipa
        fields = ["id", "nome", "membros"]


class MembroSerializer(serializers.Serializer):
    # Os Clientes não fazem parte de equipas de desenvolvimento.
    utilizador = serializers.PrimaryKeyRelatedField(
        queryset=Utilizador.objects.exclude(perfil=Perfil.CLIENTE)
    )
