from django.db import models
from django.contrib.auth.models import AbstractUser

def user_avatar_upload_to(instance, filename):
    return f"avatars/{instance.username}/{filename}"


class CustomUser(AbstractUser):
    avatar = models.ImageField(upload_to=user_avatar_upload_to, blank=True, null=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.username
