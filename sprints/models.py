from django.db import models
from django.conf import settings


class Sprint(models.Model):
    """
    Represents a sprint (time-limited work cycle containing assigned tickets).

    A sprint can be active or closed.
    """
    class Status(models.TextChoices):
        # enumerate choices for sprint status
        ACTIVE = 'ACTIVE', "Active" # first is database value, second is display value
        CLOSED = 'CLOSED', "Closed"

    # sprint status field
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    # name and description fields
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # start and end date for a sprint, fields
    start_date = models.DateField()
    end_date = models.DateField()

    # which user created this sprint, foreign key
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_sprints",
    )

    # timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # database level constraints
        constraints = [
            models.CheckConstraint( # start date must be at least earlier than end date
                condition=models.Q(
                    end_date__gte=models.F("start_date")
                ),
                name="valid_sprint_dates",
            ),
        ]
    def __str__(self):
        return self.name