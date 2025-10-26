from rest_framework import serializers
from .models import Calculation
from django.contrib.auth.models import User

class CalculationSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False, allow_null=True)
    class Meta:
        model = Calculation
        fields = '__all__'
        read_only_fields = ['result', 'created_at']

    def validate_expression(self, value):
        try:
            pass  # Just ensure the expression field is populated
        except Exception as e:
            raise serializers.ValidationError(f"Invalid expression: {e}")
        return value