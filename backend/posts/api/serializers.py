
from rest_framework import serializers
from posts.models import Post
from accounts.api.serializers import UserSerializerForPosts


class PostSerializer(serializers.ModelSerializer):
    user = UserSerializerForPosts()

    class Meta:
        model = Post
        fields = ("id", "user", "created_at", "content")

#
# class PostCreateSerializer(serializers.ModelSerializer):
#     pass