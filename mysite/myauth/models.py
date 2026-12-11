from django.conf import settings
from django.db import models


def avatars_directory_path(instance: "Profile", filename: str) -> str:
    return f"users/user_{instance.user.pk}/avatars/{filename}"


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    avatar = models.ImageField(
        null=True,
        blank=True,
        upload_to=avatars_directory_path,
    )
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)