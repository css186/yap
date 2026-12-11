from datetime import timedelta
from utils.time_helpers import utc_now
from utils.testcases import TestCase
from posts.api.models import Post

from rest_framework.test import APIClient

POST_LIST_URL = "/api/posts/"
POST_CREATE_URL = "/api/posts/"


class PostTests(TestCase):

    def setUp(self) -> None:
        self.anonymous_client = APIClient()
        self.user1 = self.create_user(
            "user1",
            "user1@mail.com"
        )
        self.posts1 = [self.create_post(self.user1) for _ in range(3)]

        self.user1_client = APIClient()
        self.user1_client.force_authenticate(user=self.user1)

        self.user2 = self.create_user(
            "user2",
            "user2@mail.com"
        )
        self.posts2 = [self.create_post(self.user2) for _ in range(2)]


    def test_hours_to_now(self):
        post = Post.objects.create(user=self.user1, content="test")
        post.created_at = utc_now() - timedelta(hours=10)
        post.save()
        self.assertEqual(post.hours_to_now, 10)


    def test_list_posts(self):
        # No query params
        response = self.anonymous_client.get(POST_LIST_URL)
        self.assertEqual(response.status_code, 400)

        # Normal requests
        response = self.anonymous_client.get(POST_LIST_URL, data={"user_id": self.user1.id})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["posts"]), 3)

        response = self.anonymous_client.get(POST_LIST_URL, data={"user_id": self.user2.id})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["posts"]), 2)

        # Test newest first
        self.assertEqual(response.data["posts"][0]["id"], self.posts2[1].id)
        self.assertEqual(response.data["posts"][1]["id"], self.posts2[0].id)

    def test_create_post(self):
        # Not authenticated
        response = self.anonymous_client.post(POST_CREATE_URL)
        self.assertEqual(response.status_code, 403)

        # Content is needed
        response = self.user1_client.post(POST_CREATE_URL)
        self.assertEqual(response.status_code, 400)

        # Content too short (len < 3)
        response = self.user1_client.post(POST_CREATE_URL, {"content": "1"})
        self.assertEqual(response.status_code, 400)

        # Content too long
        response = self.user1_client.post(POST_CREATE_URL, {"content": "0" * 256})
        self.assertEqual(response.status_code, 400)

        # Normal case
        post_count = Post.objects.count()
        response = self.user1_client.post(
            POST_LIST_URL,
            {"content": "This is a test post"}
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["content"], "This is a test post")
        self.assertEqual(response.data["user"]["id"], self.user1.id)
        self.assertEqual(Post.objects.count(), post_count + 1)