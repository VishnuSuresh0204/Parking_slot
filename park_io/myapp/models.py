from django.db import models
from django.contrib.auth.models import AbstractUser


# ---------------- LOGIN ----------------

class Login(AbstractUser):

    userType = models.CharField(
        max_length=50
    )

    viewPass = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.username


# ---------------- USER PROFILE ----------------

class UserProfile(models.Model):

    loginid = models.ForeignKey(
        Login,
        on_delete=models.CASCADE
    )

    name = models.CharField(
        max_length=200
    )

    email = models.EmailField()

    phone = models.CharField(
        max_length=20
    )

    address = models.TextField()

    profile_pic = models.ImageField(
        upload_to="user_profiles",
        null=True,
        blank=True
    )

    latitude = models.FloatField(
        null=True,
        blank=True
    )

    longitude = models.FloatField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ---------------- PARKING SLOT OWNER ----------------

class SlotOwnerProfile(models.Model):

    loginid = models.ForeignKey(
        Login,
        on_delete=models.CASCADE
    )

    name = models.CharField(
        max_length=200
    )

    email = models.EmailField()

    phone = models.CharField(
        max_length=20
    )

    address = models.TextField()

    status = models.CharField(
        max_length=30,
        default="pending"
    )

    profile_pic = models.ImageField(
        upload_to="slot_owners",
        null=True,
        blank=True
    )

    latitude = models.FloatField(
        null=True,
        blank=True
    )

    longitude = models.FloatField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name
