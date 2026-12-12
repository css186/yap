from django.db import models
from django.core.validators import MaxLengthValidator, MinLengthValidator
from django.contrib.auth.models import User
from datetime import datetime
from utils.time_helpers import utc_now

class Post(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        help_text="User who posted this post",
    )

    content = models.TextField(
        max_length=255,
        # According to the doc, max_length is not enforced
        # at the model or database level if TextField is used.
        # To retain future flexibility of DB, we enforce the length by
        # using the validator.
        validators=[MaxLengthValidator(255)],
        help_text="Content of this post",
    )

    created_at = models.DateTimeField(
        # automatically add datetime when the post record is added
        auto_now_add=True,
        help_text="Date and time when this post was created",
    )
    updated_at = models.DateTimeField(
        # automatically update the datetime when last updated
        auto_now=True,
        help_text="Date and time when this post was last updated",
    )

    class Meta:
        # Create composite index (must be a tuple)
        indexes = [
            models.Index(fields=["user", "-created_at"]),
        ]
        ordering = ("user", "-created_at")

    def __str__(self) -> str:
        return f"{self.created_at} {self.user}: {self.content}"

    @property
    def hours_to_now(self):
        # created_at has time zone, so we cannot deduct directly
        # delta = datetime.now() - self.created_at
        delta = utc_now() - self.created_at
        return delta.seconds // 3600

