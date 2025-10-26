from django.db import models
from django.contrib.auth.models import User

class Calculation(models.Model):
    expression = models.CharField(max_length=255)
    result = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='calculations')

    def __str__(self):
        return self.expression

    def clean(self):
        if not self.expression:
            raise ValidationError("Expression cannot be empty.")

from django.core.exceptions import ValidationError