from django.db import models
from django.contrib.auth.models import AbstractUser

#Placeholder
from django.contrib.auth.models import AbstractUser

#Defines the available user roles in the system.
class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', "Admin"
        EMPLOYEE = 'EMPLOYEE', "Employee"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE)