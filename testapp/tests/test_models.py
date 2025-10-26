from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_creation(self):
        calculation = Calculation.objects.create(
            expression='2 + 2',
            result=4.0,
            user=self.user
        )
        self.assertEqual(calculation.expression, '2 + 2')
        self.assertEqual(calculation.result, 4.0)
        self.assertEqual(calculation.user, self.user)
        self.assertIsNotNone(calculation.created_at)

    def test_calculation_str_method(self):
        calculation = Calculation.objects.create(
            expression='5 * 5',
            result=25.0,
            user=self.user
        )
        self.assertEqual(str(calculation), '5 * 5')

    def test_calculation_clean_method_valid(self):
        calculation = Calculation(expression='1 + 1', result=2.0, user=self.user)
        try:
            calculation.clean()  # Should not raise ValidationError
        except ValidationError:
            self.fail("ValidationError raised for valid expression")

    def test_calculation_clean_method_invalid(self):
        calculation = Calculation(expression='', result=0.0, user=self.user)
        with self.assertRaises(ValidationError) as context:
            calculation.clean()
        self.assertEqual(context.exception.message, "Expression cannot be empty.")