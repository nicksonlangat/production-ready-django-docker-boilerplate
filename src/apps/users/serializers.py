from rest_framework import serializers

from apps.common.serializers import BaseSerializer
from apps.users.models import User


class UserSerializer(BaseSerializer):
    class Meta(BaseSerializer.Meta):
        model = User
        fields = BaseSerializer.Meta.fields + ["email", "first_name", "last_name", "is_active"]
        read_only_fields = BaseSerializer.Meta.read_only_fields


class UserCreateSerializer(BaseSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta(BaseSerializer.Meta):
        model = User
        fields = BaseSerializer.Meta.fields + ["email", "password", "first_name", "last_name"]
        read_only_fields = BaseSerializer.Meta.read_only_fields


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserUpdateSerializer(BaseSerializer):
    class Meta(BaseSerializer.Meta):
        model = User
        fields = BaseSerializer.Meta.fields + ["first_name", "last_name"]
        read_only_fields = BaseSerializer.Meta.read_only_fields
