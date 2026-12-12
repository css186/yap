from rest_framework import viewsets, status
from django.contrib.auth.models import User
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from friendships.api.models import Friendship
from friendships.api.serializers import FollowerSerializer, FollowingSerializer

class FriendshipViewSet(viewsets.GenericViewSet):
    """
    Endpoint for following and unfollowing users
    """
    # Get all users
    queryset = User.objects.all()

    """
     /api/firendships/<user_id>/follow/
    <user_id>: the ID of the user that current user wants to follow
    """
    @action(methods=["GET"], detail=True, permission_classes=[AllowAny])
    def followers(self, request, pk):
        """
        Endpoint to get all the followers:
        GET /api/firendships/<user_id>/followers/

        set `detail=True`: Django will automatically invoke self.get_object()
        and use the <user_id> as PK to query the DB
        :param request: API request
        :param pk: user_id
        :return: All followers in JSON
        """
        # 1. Get users who follow PK (i.e., users points to pk)
        followers_data = (
            Friendship.objects
            .filter(to_user_id=pk)
            .select_related("from_user")
            .order_by("-created_at")
        )

        # 2. Get all the users that current user (viewer) follows
        following_ids = self._get_following_ids_helper(request.user)

        # Pass into the serializer
        serializer = FollowerSerializer(
            followers_data,
            many=True,
            context={"following_ids": following_ids},
        )

        return Response(
            {"followers": serializer.data},
            status=status.HTTP_200_OK
        )

    @action(methods=["GET"], detail=True, permission_classes=[AllowAny])
    def followings(self, request, pk):
        """
        Endpoint to get all the following users:
        GET /api/firendships/<user_id>/followings/
        :param request: API request
        :param pk: user_id
        :return: All the following users in JSON
        """
        # 1. Get the users that pk follows (i.e., pk points at whom)
        following_data = (
            Friendship.objects
            .filter(from_user_id=pk)
            .select_related("to_user")
            .order_by("-created_at")
        )

        # 2. Get all the users that current user (viewer) follows
        following_ids = self._get_following_ids_helper(request.user)
        serializer = FollowingSerializer(
            following_data,
            many=True,
            context={"following_ids": following_ids},
        )

        return Response(
            {"followings": serializer.data},
            status=status.HTTP_200_OK
        )

    @action(methods=["GET"], detail=True, permission_classes=[IsAuthenticated])
    def relationship(self, request, pk):
        """
        Endpoint to check relationship between two users (logged-in user vs. pk)
        GET /api/friendships/<user_id>/relationship/
        :param request: API request
        :param pk: user_id
        :return: Relationship response in JSON
        """
        # Get user using PK
        target_user = self.get_object()

        # Early return on looking up the same person
        if request.user.id == target_user.id:
            return Response(
                {
                    "relationship": {
                        "is_following": False,
                        "is_followed_by": False,
                        "is_mutual": False,
                    }
                },
                status=status.HTTP_200_OK,
            )

        user_is_following = Friendship.objects.filter(
            from_user=request.user,
            to_user=target_user,
        ).exists()

        is_followed_by_target = Friendship.objects.filter(
            from_user=target_user,
            to_user=request.user,
        ).exists()

        return Response(
            {
                "relationship": {
                    "is_following": user_is_following,
                    "is_followed_by": is_followed_by_target,
                    "is_mutual": is_followed_by_target and user_is_following,
            }},
            status=status.HTTP_200_OK
        )


    def list(self, request):
        """
        For display only
        :param request:
        :return:
        """
        return Response(
            {"message": "ok"},
            status=status.HTTP_200_OK
        )


    def _get_following_ids_helper(self, current_user) -> set[int]:
        """
        Helper method to get all the user IDs followed by the current logged-in user
        :param current_user: Logged-in user
        :return: IDs in set
        """
        if not current_user.is_authenticated:
            return set()
        # Find all the records that I (current_user) followed
        records = Friendship.objects.filter(from_user=current_user)
        ids = set()
        for record in records:
            ids.add(record.to_user_id)
        return ids



