from rest_framework import viewsets, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from posts.api.models import Post
from posts.api.serializers import PostSerializer, PostCreateSerializer
class PostViewSet(viewsets.GenericViewSet):
    """
    API endpoint that allows posts to be viewed or created.
    """
    queryset = Post.objects.all()
    serializer_class = PostCreateSerializer

    def get_permissions(self):
        # Anyone can see the list of posts, but need to be authenticated to create post
        if self.action == "list":
            return [AllowAny()]
        return [IsAuthenticated()]

    def list(self, request) -> Response:
        # Check whether "user_id" appears in the query parameters
        if "user_id" not in request.query_params:
            return Response("missing user_id", status=status.HTTP_400_BAD_REQUEST)

        posts = Post.objects.filter(
            user_id=request.query_params["user_id"]
        ).order_by("-created_at") # descending order

        # serializer will return a list of dict -> convert to a dict for JSON response
        serializer = PostSerializer(posts, many=True)
        return Response({"posts": serializer.data}, status=status.HTTP_200_OK)

    def create(self, request) -> Response:
        serializer = PostCreateSerializer(
            data=request.data,
            context={"request": request},
        )

        if not serializer.is_valid():
            return Response({
                "success": False,
                "message": "Invalid input.",
                "errors": serializer.errors,
            }, status=400)

        # save() will invoke `create` method  in the serializer
        post = serializer.save()
        return Response(PostSerializer(post).data, status=status.HTTP_201_CREATED)