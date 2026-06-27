from django.contrib.auth.models import User
from rest_framework import serializers

from .models import PriceAlert


class RegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password"
        ]

    password = serializers.CharField(write_only=True)

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email"),
            password=validated_data["password"]
        )


class LoginSerializer(serializers.Serializer):

    username = serializers.CharField()
    password = serializers.CharField()


class PriceAlertSerializer(serializers.ModelSerializer):

    class Meta:
        model = PriceAlert

        fields = [
            "id",
            "origin",
            "destination",
            "threshold_price",
            "status",
            "created_at"
        ]

        read_only_fields = [
            "id",
            "status",
            "created_at"
        ]