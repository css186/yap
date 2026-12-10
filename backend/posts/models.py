from django.db import models
from django.core.validators import MaxLengthValidator, MinLengthValidator
from django.contrib.auth.models import User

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

