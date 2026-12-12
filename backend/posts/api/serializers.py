
from rest_framework import serializers
from posts.api.models import Post
from accounts.api.serializers import UserSerializerForPosts


class PostSerializer(serializers.ModelSerializer):
    user = UserSerializerForPosts()

    class Meta:
        model = Post
        fields = ("id", "user", "created_at", "content")


class PostCreateSerializer(serializers.ModelSerializer):
    content = serializers.CharField(min_length=3, max_length=255)

    class Meta:
        model = Post
        fields = ("content",)

    def create(self, validated_data):
        user = self.context["request"].user
        content = validated_data["content"]
        post = Post.objects.create(user=user, content=content)
        return post
