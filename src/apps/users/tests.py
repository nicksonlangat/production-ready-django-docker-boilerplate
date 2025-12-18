from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.users.models import User
from apps.users.services import create_user_account, user_delete, user_update


class UserModelTestCase(TestCase):
    """
    Tests for User model
    """

    def test_create_user(self):
        user = User.objects.create_user(email="test@example.com", password="testpass123")
        assert user.email == "test@example.com"
        assert user.check_password("testpass123")
        assert not user.is_staff
        assert not user.is_superuser

    def test_create_superuser(self):
        user = User.objects.create_superuser(email="admin@example.com", password="adminpass123")
        assert user.email == "admin@example.com"
        assert user.is_staff
        assert user.is_superuser

    def test_user_str(self):
        user = User.objects.create_user(email="test@example.com", password="testpass123")
        assert str(user) == "test@example.com"


class UserServiceTestCase(TestCase):
    """
    Tests for User services
    """

    def test_create_user_account(self):
        user = create_user_account(
            email="service@example.com",
            password="servicepass123",
            first_name="Test",
            last_name="User",
        )
        assert user.email == "service@example.com"
        assert user.first_name == "Test"
        assert user.last_name == "User"

    def test_user_update(self):
        user = create_user_account(email="update@example.com", password="testpass123")
        updated_user = user_update(user=user, data={"first_name": "Updated", "last_name": "Name"})
        assert updated_user.first_name == "Updated"
        assert updated_user.last_name == "Name"

    def test_user_delete(self):
        user = create_user_account(email="delete@example.com", password="testpass123")
        user_id = user.id
        user_delete(user=user)
        assert not User.objects.filter(id=user_id).exists()


class UserRegistrationAPITestCase(APITestCase):
    """
    Tests for user registration endpoint
    """

    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse("users:register")

    def test_register_user_success(self):
        data = {
            "email": "newuser@example.com",
            "password": "securepass123",
            "first_name": "John",
            "last_name": "Doe",
        }
        response = self.client.post(self.register_url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["email"] == "newuser@example.com"
        assert response.data["first_name"] == "John"
        assert response.data["last_name"] == "Doe"
        assert "password" not in response.data
        assert "id" in response.data
        assert "created_at" in response.data

    def test_register_user_invalid_email(self):
        data = {
            "email": "invalid-email",
            "password": "securepass123",
            "first_name": "John",
            "last_name": "Doe",
        }
        response = self.client.post(self.register_url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_user_short_password(self):
        data = {
            "email": "test@example.com",
            "password": "short",
            "first_name": "John",
            "last_name": "Doe",
        }
        response = self.client.post(self.register_url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_duplicate_email(self):
        # Create first user
        User.objects.create_user(email="duplicate@example.com", password="testpass123")
        # Try to create second user with same email
        data = {
            "email": "duplicate@example.com",
            "password": "securepass123",
            "first_name": "John",
            "last_name": "Doe",
        }
        response = self.client.post(self.register_url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


class UserLoginAPITestCase(APITestCase):
    """
    Tests for JWT authentication
    """

    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse("users:login")
        self.user = User.objects.create_user(email="testuser@example.com", password="testpass123")

    def test_login_success(self):
        data = {"email": "testuser@example.com", "password": "testpass123"}
        response = self.client.post(self.login_url, data)
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_login_invalid_credentials(self):
        data = {"email": "testuser@example.com", "password": "wrongpassword"}
        response = self.client.post(self.login_url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_nonexistent_user(self):
        data = {"email": "nonexistent@example.com", "password": "testpass123"}
        response = self.client.post(self.login_url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TokenRefreshAPITestCase(APITestCase):
    """
    Tests for JWT token refresh
    """

    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse("users:login")
        self.refresh_url = reverse("users:token_refresh")
        self.user = User.objects.create_user(email="testuser@example.com", password="testpass123")

    def test_token_refresh_success(self):
        # First login to get tokens
        login_data = {"email": "testuser@example.com", "password": "testpass123"}
        login_response = self.client.post(self.login_url, login_data)
        refresh_token = login_response.data["refresh"]

        # Refresh the token
        refresh_data = {"refresh": refresh_token}
        response = self.client.post(self.refresh_url, refresh_data)
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data

    def test_token_refresh_invalid_token(self):
        data = {"refresh": "invalid-token"}
        response = self.client.post(self.refresh_url, data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class UserMeAPITestCase(APITestCase):
    """
    Tests for current user endpoint
    """

    def setUp(self):
        self.client = APIClient()
        self.me_url = reverse("users:me")
        self.user = User.objects.create_user(
            email="testuser@example.com",
            password="testpass123",
            first_name="Test",
            last_name="User",
        )

    def test_get_current_user_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.me_url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == "testuser@example.com"
        assert response.data["first_name"] == "Test"
        assert response.data["last_name"] == "User"

    def test_get_current_user_unauthenticated(self):
        response = self.client.get(self.me_url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class UserDetailAPITestCase(APITestCase):
    """
    Tests for user detail endpoint (CRUD by ID)
    """

    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            email="user1@example.com", password="testpass123", first_name="User", last_name="One"
        )
        self.user2 = User.objects.create_user(
            email="user2@example.com", password="testpass123", first_name="User", last_name="Two"
        )

    def test_get_user_by_id_authenticated(self):
        self.client.force_authenticate(user=self.user1)
        url = reverse("users:user-detail", kwargs={"user_id": str(self.user2.id)})
        response = self.client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == "user2@example.com"
        assert response.data["first_name"] == "User"
        assert response.data["last_name"] == "Two"

    def test_get_user_by_id_unauthenticated(self):
        url = reverse("users:user-detail", kwargs={"user_id": str(self.user2.id)})
        response = self.client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_user_by_id(self):
        self.client.force_authenticate(user=self.user1)
        url = reverse("users:user-detail", kwargs={"user_id": str(self.user2.id)})
        data = {"first_name": "Updated", "last_name": "Name"}
        response = self.client.patch(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["first_name"] == "Updated"
        assert response.data["last_name"] == "Name"

        # Verify the update persisted
        self.user2.refresh_from_db()
        assert self.user2.first_name == "Updated"
        assert self.user2.last_name == "Name"

    def test_delete_user_by_id(self):
        self.client.force_authenticate(user=self.user1)
        user_id = self.user2.id
        url = reverse("users:user-detail", kwargs={"user_id": str(user_id)})
        response = self.client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not User.objects.filter(id=user_id).exists()

    def test_get_nonexistent_user(self):
        self.client.force_authenticate(user=self.user1)
        url = reverse(
            "users:user-detail", kwargs={"user_id": "00000000-0000-0000-0000-000000000000"}
        )
        response = self.client.get(url)
        assert response.status_code == status.HTTP_404_NOT_FOUND
