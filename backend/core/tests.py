from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser


class AuthApiTests(APITestCase):
    def test_register_user_returns_tokens(self):
        payload = {
            "username": "testuser",
            "email": "tester@example.com",
            "password1": "securepass123",
            "password2": "securepass123",
        }

        response = self.client.post(reverse("register-user"), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(CustomUser.objects.filter(email=payload["email"]).exists())
        self.assertIn("tokens", response.data)
        self.assertIn("access", response.data["tokens"])
        self.assertIn("refresh", response.data["tokens"])

    def test_register_user_rejects_mismatched_passwords(self):
        payload = {
            "username": "mismatchuser",
            "email": "mismatch@example.com",
            "password1": "securepass123",
            "password2": "differentpass123",
        }

        response = self.client.post(reverse("register-user"), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(CustomUser.objects.filter(email=payload["email"]).exists())

    def test_login_returns_user_and_tokens(self):
        password = "securepass123"
        user = CustomUser.objects.create_user(
            username="Existing User",
            email="existing@example.com",
            password=password,
        )

        response = self.client.post(
            reverse("login-user"),
            {"email": user.email, "password": password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], user.email)
        self.assertIn("tokens", response.data)

    def test_user_info_requires_authentication(self):
        response = self.client.get(reverse("user-info"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_info_returns_authenticated_user(self):
        user = CustomUser.objects.create_user(
            username="Profile User",
            email="profile@example.com",
            password="securepass123",
        )
        self.client.force_authenticate(user=user)

        response = self.client.get(reverse("user-info"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], user.email)
        self.assertEqual(response.data["username"], user.username)

    def test_logout_blacklists_refresh_token(self):
        user = CustomUser.objects.create_user(
            username="Logout User",
            email="logout@example.com",
            password="securepass123",
        )
        refresh = RefreshToken.for_user(user)
        self.client.force_authenticate(user=user)

        response = self.client.post(
            reverse("logout-user"),
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)
