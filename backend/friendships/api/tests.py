from datetime import timedelta

from rest_framework.test import APIClient

from friendships.api.models import Friendship
from utils.testcases import TestCase
from utils.time_helpers import utc_now

FOLLOW_URL = "/api/friendships/{}/follow/"
UNFOLLOW_URL = "/api/friendships/{}/unfollow/"
FOLLOWERS_URL = "/api/friendships/{}/followers/"
FOLLOWINGS_URL = "/api/friendships/{}/followings/"
RELATIONSHIP_URL = "/api/friendships/{}/relationship/"
FRIENDSHIP_LIST_URL = "/api/friendships/"


class FriendshipTests(TestCase):

    def setUp(self) -> None:
        self.anonymous_client = APIClient()

        self.user1 = self.create_user("user1", "user1@mail.com")
        self.user1_client = APIClient()
        self.user1_client.force_authenticate(user=self.user1)

        self.user2 = self.create_user("user2", "user2@mail.com")
        self.user2_client = APIClient()
        self.user2_client.force_authenticate(user=self.user2)

        self.user3 = self.create_user("user3", "user3@mail.com")

    def test_list(self):
        response = self.anonymous_client.get(FRIENDSHIP_LIST_URL)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"message": "ok"})

    def test_follow(self):
        url = FOLLOW_URL.format(self.user2.id)

        # Unauthenticated users cannot follow
        response = self.anonymous_client.post(url)
        self.assertEqual(response.status_code, 403)

        # GET request is not allowed
        response = self.user1_client.get(url)
        self.assertEqual(response.status_code, 405)

        # Target user does not exist / non-numeric pk
        response = self.user1_client.post(FOLLOW_URL.format(999999))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["success"], False)

        response = self.user1_client.post(FOLLOW_URL.format("abc"))
        self.assertEqual(response.status_code, 404)

        # Cannot follow yourself
        response = self.user1_client.post(FOLLOW_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["success"], False)

        # Follow succeeds
        count = Friendship.objects.count()
        response = self.user1_client.post(url)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user"]["id"], self.user2.id)
        self.assertEqual(response.data["user"]["username"], self.user2.username)
        self.assertEqual(response.data["has_followed"], True)
        self.assertIn("created_at", response.data)
        self.assertEqual(Friendship.objects.count(), count + 1)

        # Cannot follow the same user twice
        response = self.user1_client.post(url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Friendship.objects.count(), count + 1)

    def test_unfollow(self):
        url = UNFOLLOW_URL.format(self.user2.id)

        # Unauthenticated users cannot unfollow
        response = self.anonymous_client.post(url)
        self.assertEqual(response.status_code, 403)

        # GET request is not allowed
        response = self.user1_client.get(url)
        self.assertEqual(response.status_code, 405)

        # Target user does not exist
        response = self.user1_client.post(UNFOLLOW_URL.format(999999))
        self.assertEqual(response.status_code, 404)

        # Cannot unfollow yourself
        response = self.user1_client.post(UNFOLLOW_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["success"], False)

        # Unfollowing a user not currently followed returns deleted == 0
        response = self.user1_client.post(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["deleted"], 0)

        # Unfollowing a followed user deletes the record (deleted == 1)
        Friendship.objects.create(from_user=self.user1, to_user=self.user2)
        response = self.user1_client.post(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["deleted"], 1)
        self.assertFalse(
            Friendship.objects.filter(from_user=self.user1, to_user=self.user2).exists()
        )

    def test_followers(self):
        # Target user does not exist / non-numeric pk
        response = self.anonymous_client.get(FOLLOWERS_URL.format(999999))
        self.assertEqual(response.status_code, 404)

        response = self.anonymous_client.get(FOLLOWERS_URL.format("abc"))
        self.assertEqual(response.status_code, 404)

        # Create user2 -> user1 (older) and user3 -> user1 (newer)
        f1 = Friendship.objects.create(from_user=self.user2, to_user=self.user1)
        Friendship.objects.filter(id=f1.id).update(
            created_at=utc_now() - timedelta(hours=1)
        )
        Friendship.objects.create(from_user=self.user3, to_user=self.user1)

        # Anonymous viewer: all has_followed are False, ordered newest first
        response = self.anonymous_client.get(FOLLOWERS_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 200)
        followers = response.data["followers"]
        self.assertEqual(len(followers), 2)
        self.assertEqual(followers[0]["user"]["id"], self.user3.id)
        self.assertEqual(followers[0]["has_followed"], False)
        self.assertEqual(followers[1]["user"]["id"], self.user2.id)
        self.assertEqual(followers[1]["has_followed"], False)

        # user2 follows user3, then user2 views user1's followers
        Friendship.objects.create(from_user=self.user2, to_user=self.user3)
        response = self.user2_client.get(FOLLOWERS_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 200)
        followers = response.data["followers"]
        self.assertEqual(followers[0]["user"]["id"], self.user3.id)
        self.assertEqual(followers[0]["has_followed"], True)
        self.assertEqual(followers[1]["user"]["id"], self.user2.id)
        self.assertEqual(followers[1]["has_followed"], False)  # viewer self is False

    def test_followings(self):
        # Target user does not exist / non-numeric pk
        response = self.anonymous_client.get(FOLLOWINGS_URL.format(999999))
        self.assertEqual(response.status_code, 404)

        response = self.anonymous_client.get(FOLLOWINGS_URL.format("abc"))
        self.assertEqual(response.status_code, 404)

        # Create user1 -> user2 (older) and user1 -> user3 (newer)
        f1 = Friendship.objects.create(from_user=self.user1, to_user=self.user2)
        Friendship.objects.filter(id=f1.id).update(
            created_at=utc_now() - timedelta(hours=1)
        )
        Friendship.objects.create(from_user=self.user1, to_user=self.user3)

        # Anonymous viewer
        response = self.anonymous_client.get(FOLLOWINGS_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 200)
        followings = response.data["followings"]
        self.assertEqual(len(followings), 2)
        self.assertEqual(followings[0]["user"]["id"], self.user3.id)
        self.assertEqual(followings[0]["has_followed"], False)
        self.assertEqual(followings[1]["user"]["id"], self.user2.id)
        self.assertEqual(followings[1]["has_followed"], False)

        # user2 follows user3, then user2 views user1's followings
        Friendship.objects.create(from_user=self.user2, to_user=self.user3)
        response = self.user2_client.get(FOLLOWINGS_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 200)
        followings = response.data["followings"]
        self.assertEqual(followings[0]["user"]["id"], self.user3.id)
        self.assertEqual(followings[0]["has_followed"], True)
        self.assertEqual(followings[1]["user"]["id"], self.user2.id)
        self.assertEqual(followings[1]["has_followed"], False)

    def test_relationship(self):
        # Unauthenticated users cannot query relationship
        response = self.anonymous_client.get(RELATIONSHIP_URL.format(self.user2.id))
        self.assertEqual(response.status_code, 403)

        # Target user does not exist
        response = self.user1_client.get(RELATIONSHIP_URL.format(999999))
        self.assertEqual(response.status_code, 404)

        # Checking yourself returns all False (early return)
        response = self.user1_client.get(RELATIONSHIP_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["relationship"],
            {"is_following": False, "is_followed_by": False, "is_mutual": False},
        )

        # One-way follow (user1 -> user2)
        Friendship.objects.create(from_user=self.user1, to_user=self.user2)
        response = self.user1_client.get(RELATIONSHIP_URL.format(self.user2.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["relationship"],
            {"is_following": True, "is_followed_by": False, "is_mutual": False},
        )

        # From user2's perspective viewing user1
        response = self.user2_client.get(RELATIONSHIP_URL.format(self.user1.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["relationship"],
            {"is_following": False, "is_followed_by": True, "is_mutual": False},
        )

        # Mutual follow (add user2 -> user1)
        Friendship.objects.create(from_user=self.user2, to_user=self.user1)
        response = self.user1_client.get(RELATIONSHIP_URL.format(self.user2.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["relationship"],
            {"is_following": True, "is_followed_by": True, "is_mutual": True},
        )