from django.db import models
from django.contrib.auth.models import User


class Friendship(models.Model):
    """
    Define the following-follower relationship
    <follower> follows <followed_user>
    """
    follower = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        # the user filter his following users using `following_friendship`
        related_name="following_friendships",
        help_text="The user who follows others",
    )

    followed_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        # the user filter his followers using `follower_friendship`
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
            models.Index(fields=["follower_id", "created_at"]),
            # Get all the users that followed me, ordered by time
            models.Index(fields=["followed_user_id", "created_at"]),
        ]
        # To prevent duplicated relationships (e.g., high concurrency)
        # Deduplicate at DB level.
        constraints = [
            models.UniqueConstraint(
                fields=["follower_id", "followed_user_id"],
                name="unique_follower_followed_user",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.follower} followed {self.followed_user}"