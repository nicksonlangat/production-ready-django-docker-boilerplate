from django.db.models import QuerySet
from django.shortcuts import get_object_or_404

from apps.users.models import User


def user_get_active_staff() -> QuerySet[User]:
    """
    Business logic for fetching a specific subset of users.
    """
    return User.objects.filter(is_active=True, is_staff=True).order_by("-created_at")


def user_get_by_email(*, email: str) -> User:
    return User.objects.get(email=email)


def user_get_login_data(*, user: User) -> User:
    """
    Example of a selector that might fetch a user
    with specific related data or pre-calculations.
    """
    return User.objects.get(id=user.id)


def user_get_me(*, user: User) -> User:
    """
    Returns the current user instance.
    """
    return user


def user_get_by_id(*, user_id: str) -> User:
    return get_object_or_404(User, id=user_id)
