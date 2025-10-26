from django.test import TestCase
from rest_framework.exceptions import ValidationError as DRFValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {'expression': '1 + 1', 'user': self.user.pk}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_serializer_invalid_data_empty_expression(self):
        data = {'expression': '', 'user': self.user.pk}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('expression', serializer.errors)

    def test_serializer_validate_expression_valid(self):
        serializer = CalculationSerializer()
        validated_expression = serializer.validate_expression('2 * 3')
        self.assertEqual(validated_expression, '2 * 3')

    def test_serializer_validate_expression_invalid(self):
        serializer = CalculationSerializer()
        validated_expression = serializer.validate_expression('test')
        self.assertEqual(validated_expression, 'test')

    def test_serializer_create(self):
        data = {'expression': '2 + 2', 'user': self.user.pk}
        serializer = CalculationSerializer(data=data)
        serializer.is_valid(raise_exception=True)  # Ensure it's valid before creating
        calculation = serializer.save()
        self.assertEqual(calculation.expression, '2 + 2')
        self.assertEqual(calculation.user, self.user)
        self.assertIsNotNone(calculation.result)
        self.assertIsNotNone(calculation.created_at)

    def test_serializer_update(self):
        calculation = Calculation.objects.create(expression='1 + 1', result=2.0, user=self.user)
        data = {'expression': '3 + 3'}
        serializer = CalculationSerializer(calculation, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        calculation.refresh_from_db()  # Refresh from the database
        self.assertEqual(calculation.expression, '3 + 3')