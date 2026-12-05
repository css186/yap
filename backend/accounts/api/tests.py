from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

LOGIN_URL = "/api/accounts/login/"
LOGOUT_URL = "/api/accounts/logout/"
SIGNUP_URL = "/api/accounts/signup/"
LOGIN_STATUS_URL = "/api/accounts/login_status/"


class AccountApiTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = self.createUser(
            username="admin",
            email="admin@gmail.com",
            password="0000"
        )

    def createUser(self, username, email, password):
        return User.objects.create_user(username, email, password)

    def test_login(self):
        # GET is not allowed
        response = self.client.get(LOGIN_URL)
        self.assertEqual(response.status_code, 405)

        # Missing fields
        response = self.client.post(LOGIN_URL, {})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])
        self.assertIn("username", response.data["errors"])
        self.assertIn("password", response.data["errors"])

        # Non-existent username
        response = self.client.post(LOGIN_URL, {
            "username": "nonexistent",
            "password": "0000",
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])
        self.assertIn("username", response.data["errors"])

        # Wrong password
        response = self.client.post(LOGIN_URL, {
            "username": self.user.username,
            "password": "wrongpassword",
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["message"], "Username or password does not match.")

        # Verify still not logged in
        response = self.client.get(LOGIN_STATUS_URL)
        self.assertFalse(response.data["has_logged_in"])

        # Successful login
        response = self.client.post(LOGIN_URL, {
            "username": self.user.username,
            "password": "0000",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["user"], {
            "username": "admin",
            "email": "admin@gmail.com",
        })

        # Verify logged in
        response = self.client.get(LOGIN_STATUS_URL)
        self.assertTrue(response.data["has_logged_in"])

    def test_logout(self):
        # GET is not allowed
        response = self.client.get(LOGOUT_URL)
        self.assertEqual(response.status_code, 405)

        # Logout when not logged in still succeeds
        response = self.client.post(LOGOUT_URL)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])

        # Login first, then logout
        self.client.post(LOGIN_URL, {
            "username": self.user.username,
            "password": "0000",
        })
        response = self.client.get(LOGIN_STATUS_URL)
        self.assertTrue(response.data["has_logged_in"])

        response = self.client.post(LOGOUT_URL)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])

        # Verify logged out
        response = self.client.get(LOGIN_STATUS_URL)
        self.assertFalse(response.data["has_logged_in"])
        self.assertNotIn("user", response.data)

    def test_login_status(self):
        # POST is not allowed
        response = self.client.post(LOGIN_STATUS_URL)
        self.assertEqual(response.status_code, 405)

        # Unauthenticated status
        response = self.client.get(LOGIN_STATUS_URL)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["has_logged_in"])
        self.assertIn("ip", response.data)
        self.assertNotIn("user", response.data)

        # Authenticated status
        self.client.post(LOGIN_URL, {
            "username": self.user.username,
            "password": "0000",
        })
        response = self.client.get(LOGIN_STATUS_URL)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["has_logged_in"])
        self.assertIn("ip", response.data)
        self.assertEqual(response.data["user"], {
            "username": "admin",
            "email": "admin@gmail.com",
        })

    def test_signup(self):
        valid_data = {
            "username": "Someone_1",
            "email": "Someone@Example.com",
            "password": "StrongPassword!99",
        }

        # GET is not allowed
        response = self.client.get(SIGNUP_URL)
        self.assertEqual(response.status_code, 405)

        # Invalid email format
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "email": "not-an-email",
        })
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])
        self.assertIn("email", response.data["errors"])

        # Username too short (< 6 chars)
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "username": "short",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data["errors"])

        # Username too long (> 20 chars)
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "username": "a" * 21,
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data["errors"])

        # Username with invalid characters
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "username": "bad-name!",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data["errors"])

        # Username entirely numeric
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "username": "123456",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data["errors"])

        # Duplicate email (case-insensitive against setUp user)
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "email": "ADMIN@GMAIL.COM",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data["errors"])

        # Password too short (< 8 chars)
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "password": "Abc!123",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data["errors"])

        # Password entirely numeric
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "password": "1234567890",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data["errors"])

        # Password too common
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "password": "password",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data["errors"])

        # Password too similar to username
        response = self.client.post(SIGNUP_URL, {
            **valid_data,
            "password": "Someone_1!",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data["errors"])

        # Successful signup
        response = self.client.post(SIGNUP_URL, valid_data)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["user"], {
            "username": "someone_1",
            "email": "someone@example.com",
        })
        self.assertTrue(User.objects.filter(username="someone_1").exists())

        # Verify user is logged in after signup
        status_response = self.client.get(LOGIN_STATUS_URL)
        self.assertTrue(status_response.data["has_logged_in"])
        self.assertEqual(status_response.data["user"]["username"], "someone_1")

        # Duplicate username (case-insensitive against newly created user)
        response = self.client.post(SIGNUP_URL, {
            "username": "SOMEONE_1",
            "email": "other@example.com",
            "password": "StrongPassword!99",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data["errors"])
