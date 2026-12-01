from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import  Token
from accounts.models import User



class UserModelTest(TestCase):
    #Test 1: Check that a new user gets the Employee role by default.
    def test_create_employee(self):
        user = User.objects.create_user(username="employee1", password="testpassword123")
        self.assertEqual(user.role, User.Role.EMPLOYEE)

    #Test 2: Check that an Admin user can be created.
    def test_create_admin(self):
        user = User.objects.create_user(username="admin", password="testpassword",role=User.Role.ADMIN)
        self.assertEqual(user.role, User.Role.ADMIN)

    #Test 3: Check that the user's password is securely hashed.
    def test_password_is_hashed(self):
        user = User.objects.create_user(username="employee2", password="testpassword123")

        self.assertNotEqual(user.password, "testpassword123")
        self.assertTrue(user.check_password("testpassword123"))

class AuthenticationTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testemployee", password="testpassword123")

    #Test 4: Check that a new user can register.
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

    #Test 5: Check that a registered user can log in and receive a token.
    def test_user_login(self):
        url = reverse('login')

        data = {
            "username": "testemployee",
            "password": "testpassword123",
        }
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    #Test 6: Check that an authenticated user can log out.
    def test_user_logout(self):
        token = Token.objects.create(user=self.user)

        self.client.credentials(HTTP_AUTHORIZATION=F"Token {token.key}")

        url = reverse('logout')
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=self.user).exists())

    #Test 7: Check that an unauthenticated user cannot log out.
    def test_logout_without_authentication(self):
        url = reverse('logout')

        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)















