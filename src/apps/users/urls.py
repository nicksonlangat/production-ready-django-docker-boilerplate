from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import LoginApi, UserDetailApi, UserMeApi, UserRegisterApi

app_name = "users"

urlpatterns = [
    path("register/", UserRegisterApi.as_view(), name="register"),
    path("login/", LoginApi.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("me/", UserMeApi.as_view(), name="me"),
    path("<str:user_id>/", UserDetailApi.as_view(), name="user-detail"),
]
