from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import  Token
from accounts.models import User



class UserModelTest(TestCase):

    def test_create_employee(self):
        user = User.objects.create_user(username="employee1", password="testpassword123")
        self.assertEqual(user.role, User.Role.EMPLOYEE)

    def test_create_admin(self):
        user = User.objects.create_user(username="admin", password="testpassword",role=User.Role.ADMIN)
        self.assertEqual(user.role, User.Role.ADMIN)

    def test_password_is_hashed(self):
        user = User.objects.create_user(username="employee2", password="testpassword123")

        self.assertNotEqual(user.password, "testpassword123")
        self.assertTrue(user.check_password("testpassword123"))

class AuthenticationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testemployee", password="testpassword123")

    def test_user_registration(self):
        url = reverse('register')

        data = {
            'username': 'newemployee',
            'password': 'newpassword123',
            'email': 'newemployee@example.com',
        }

        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newemployee").exists())

    def test_user_login(self):
        url = reverse('login')

        data = {
            "username": "testemployee",
            "password": "testpassword123",
        }
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_user_logout(self):
        token = Token.objects.create(user=self.user)

        self.client.credentials(HTTP_AUTHORIZATION=F"Token {token.key}")

        url = reverse('logout')
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=self.user).exists())

    def test_logout_without_authentication(self):
        url = reverse('logout')

        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)















