from django.db import models
from django.contrib.auth.models import User


class Friendship(models.Model):
    """
    Define the following-follower relationship
    <from_user> follows <to_user>
    """
    from_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="following_friendships",
        help_text="The user who initiates the follow",
    )

    to_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="follower_friendships",
        help_text="The user being followed",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="The date and time when the relationship was created",
    )

    class Meta:
        indexes = [
            # Get all the users I followed, ordered by time
            models.Index(fields=["from_user_id", "created_at"]),
            # Get all the users that followed me, ordered by time
            models.Index(fields=["to_user_id", "created_at"]),
        ]
        # To prevent duplicated relationships (e.g., high concurrency)
        # Deduplicate at DB level.
        constraints = [
            models.UniqueConstraint(
                fields=["from_user_id", "to_user_id"],
                name="unique_from_user_to_user",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.from_user}: {self.from_user_id} followed {self.to_user}: {self.to_user_id}"