from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json
from decimal import Decimal

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the user

    def test_calculation_list_get(self):
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_calculation_create_post_valid(self):
        url = reverse('calculation-list')
        data = {'expression': '10 + 5'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '10 + 5')
        self.assertEqual(Decimal(response.data['result']), Decimal('15'))  # Use Decimal for accurate comparison
        self.assertEqual(response.data['user'], self.user.pk)

    def test_calculation_create_post_invalid_division_by_zero(self):
        url = reverse('calculation-list')
        data = {'expression': '100 / 0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertIn("division by zero", response.data['error'].lower())

    def test_calculation_create_post_invalid_non_numeric(self):
        url = reverse('calculation-list')
        data = {'expression': '20 * abc'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertIn("name 'abc' is not defined", response.data['error'].lower()) #Error message depends on Python version
        
    def test_calculation_detail_get_valid(self):
        calculation = Calculation.objects.create(expression='7 / 2', result=3.5, user=self.user)
        url = reverse('calculation-detail', args=[calculation.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(response.data['result']), Decimal('3.5'))
        self.assertEqual(response.data['expression'], '7 / 2')
    def test_calculation_detail_get_invalid(self):
        url = reverse('calculation-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_calculation_detail_put_valid(self):
        calculation = Calculation.objects.create(expression='7 / 2', result=3.5, user=self.user)
        url = reverse('calculation-detail', args=[calculation.pk])
        data = {'expression': '10 / 2'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['expression'], '10 / 2')
        self.assertEqual(Decimal(response.data['result']), Decimal('5.0'))
        self.assertEqual(response.data['user'], self.user.pk)
    def test_calculation_detail_delete_valid(self):
        calculation = Calculation.objects.create(expression='7 / 2', result=3.5, user=self.user)
        url = reverse('calculation-detail', args=[calculation.pk])
        response = self.client.delete(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Calculation.objects.filter(pk=calculation.pk).exists())
    def test_calculation_create_post_valid_int(self):
        url = reverse('calculation-list')
        data = {'expression': '12345'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '12345')
        self.assertEqual(Decimal(response.data['result']), Decimal('12345'))
        self.assertEqual(response.data['user'], self.user.pk)
    def test_calculation_create_post_valid_float(self):
        url = reverse('calculation-list')
        data = {'expression': '3.14159'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['expression'], '3.14159')
        self.assertEqual(Decimal(response.data['result']), Decimal('3.14159'))
        self.assertEqual(response.data['user'], self.user.pk)

    def test_calculation_detail_put_with_null_user(self):
        calculation = Calculation.objects.create(expression='7 / 2', result=3.5, user=self.user)
        url = reverse('calculation-detail', args=[calculation.pk])
        data = {'expression': '10 / 2', 'user': None}  # Simulate no user
        response = self.client.put(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Expect successful update
        self.assertEqual(response.data['expression'], '10 / 2')
        self.assertEqual(Decimal(response.data['result']), Decimal('5.0'))
        self.assertEqual(response.data['user'], self.user.pk)  # Ensure user defaults to current user