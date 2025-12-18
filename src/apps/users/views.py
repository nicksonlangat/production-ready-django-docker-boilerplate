from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.users.selectors import user_get_by_id, user_get_me
from apps.users.serializers import UserCreateSerializer, UserSerializer
from apps.users.services import create_user_account, user_delete, user_update


class UserRegisterApi(APIView):
    """
    POST: Uses a SERVICE to create a user and trigger side effects.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = create_user_account(**serializer.validated_data)

        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginApi(TokenObtainPairView):
    """
    POST: Takes email and password, returns access and refresh tokens.
    Uses SimpleJWT's internal service logic.
    """

    permission_classes = [AllowAny]


class UserMeApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Fetch current logged in user"""
        user = user_get_me(user=request.user)
        serializer = UserSerializer(user)
        return Response(serializer.data)


class UserDetailApi(APIView):
    """
    GET: Uses a SELECTOR to fetch data with specific annotations or logic.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        # The Selector handles the 'Read' logic
        user = user_get_by_id(user_id=user_id)

        serializer = UserSerializer(user)
        return Response(serializer.data)

    def patch(self, request, user_id):
        """Update user by ID"""
        user = user_get_by_id(user_id=user_id)
        serializer = UserSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        user = user_update(user=user, data=serializer.validated_data)

        return Response(UserSerializer(user).data)

    def delete(self, request, user_id):
        """Delete user by ID"""
        user = user_get_by_id(user_id=user_id)
        user_delete(user=user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class LogoutApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response(status=status.HTTP_400_BAD_REQUEST)
