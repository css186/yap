from rest_framework import viewsets, status
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny

from friendships.api.models import Friendship


class FriendshipViewSet(viewsets.GenericViewSet):
    """
    Endpoint for following and unfollowing users
    """
    # Get all users
    queryset = User.objects.all()

    """
    set `detail=True`: Django will automatically invoke self.get_object()
    and use the <user_id> as PK to query the DB
    
     /api/firendships/<user_id>/follow/
    <user_id>: the ID of the user that current user wants to follow
    """
    @action(methods=["GET"], detail=True, permission_classes=[AllowAny])
    def followers(self, request, pk):
        """
        Endpoint to get all the followers
        :param request: API request
        :param pk: user_id
        :return: All followers in JSON
        """
        followers_data = Friendship.objects.filter(followed_user_id=pk).order_by("-created_at")
        serializer = FollowerSerializer(followers_data, many=True)
        return Response({
            "followers": serializer.data
        }, status=status.HTTP_200_OK)



