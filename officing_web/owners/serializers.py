from rest_framework import serializers

class OwnerResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()