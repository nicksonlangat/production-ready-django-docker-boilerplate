from django.db import transaction

from apps.users.models import User


@transaction.atomic
def create_user_account(*, email: str, password: str, **extra_fields) -> User:
    """
    Business logic for creating a user.
    Can trigger emails or external API calls here.
    """
    user = User.objects.create_user(email=email, password=password, **extra_fields)
    # You could add other 'Actions' here:
    # send_welcome_email(user.id)
    # create_default_profile(user)
    return user


@transaction.atomic
def user_update(*, user: User, data) -> User:
    """
    Updates user fields. Uses a dictionary 'data' usually
    passed from serializer.validated_data.
    """
    non_side_effect_fields = ["first_name", "last_name"]

    for field in non_side_effect_fields:
        if field in data:
            setattr(user, field, data[field])

    user.full_clean()
    user.save()
    return user


@transaction.atomic
def user_delete(*, user: User):
    user.delete()
