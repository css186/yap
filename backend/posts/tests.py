from datetime import timedelta
from utils.time_helpers import utc_now
from django.test import TestCase
from django.contrib.auth.models import User
from posts.models import Post

class PostTests(TestCase):

    def test_hours_to_now(self):
        user1 = User.objects.create_user(
            username="user1"
        )
        post = Post.objects.create(user=user1, content="test")
        post.created_at = utc_now() - timedelta(hours=10)
        post.save()
        self.assertEqual(post.hours_to_now, 10)