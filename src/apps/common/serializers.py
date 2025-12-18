from rest_framework import serializers


class BaseSerializer(serializers.ModelSerializer):
    """
    Abstract serializer to handle common fields (UUID, timestamps).
    Ensures that metadata fields are always read-only.
    """

    class Meta:
        abstract = True
        fields = ["id", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
