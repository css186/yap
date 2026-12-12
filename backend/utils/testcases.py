from django.test import TestCase as DjangoTestCase
from django.contrib.auth.models import User
from posts.api.models import Post


class TestCase(DjangoTestCase):

    def create_user(self, username, email=None, password=None):
        if not password:
            password = "some password"
        if not email:
            email = f"{username}@localhost"
        return User.objects.create_user(username, email, password)
        # Cannot use User.objects.create() because password should be hashed
        # .create_user() will hash the password (from official docs)
        return User.objects.create_user(username, email, password)


    def create_post(self, user, content=None):
        if not content:
            content = "default unit test content"
        return Post.objects.create(user=user, content=content)