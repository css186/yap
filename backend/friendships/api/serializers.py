from rest_framework import serializers

from accounts.api.serializers import UserSerializerForFriendships
from friendships.api.models import Friendship

class FollowerSerializer(serializers.ModelSerializer):
    # Get all the "from_user"
    user = UserSerializerForFriendships(source="from_user")
    has_followed = serializers.SerializerMethodField()

    class Meta:
        model = Friendship
        fields = (
            "user",
            "created_at",
            "has_followed"
        )

    def get_has_followed(self, friendship: Friendship) -> bool:
        # Lookup relationship from the ID set sent in the context
        # so that no need to query DB again
        following_ids = self.context.get("following_ids", set())

        # if the from_user_id is in the following id,
        # it means current user is also following from_user, return True
        # Example: A follows B, C is the viewer watching B's followers
        # If A's ID is in C's following list, return True because C is also following A
        return friendship.from_user_id in following_ids

class FollowingSerializer(serializers.ModelSerializer):
    # Get all the "to_user"
    user = UserSerializerForFriendships(source="to_user")
    has_followed = serializers.SerializerMethodField()

    class Meta:
        model = Friendship
        fields = (
            "user",
            "created_at",
            "has_followed"
        )

    def get_has_followed(self, friendship: Friendship) -> bool:
        following_ids = self.context.get("following_ids", set())
        # Example: A follows B, C is the viewer watching A's following list
        # If B's ID is in C's following list, return True because C is also following B
        return friendship.to_user_id in following_ids

class CreateFriendshipSerializer(serializers.ModelSerializer):
    from_user_id = serializers.IntegerField()
    to_user_id = serializers.IntegerField()

    class Meta:
        model = Friendship
        fields = ("from_user_id", "to_user_id")


    def validate(self, attrs):
        user_id = attrs["from_user_id"]
        target_id = attrs["to_user_id"]

        # Raise exception if same user_id is found
        if user_id == target_id:
            raise serializers.ValidationError({
                "message": "You cannot follow yourself."
            })

        is_following = Friendship.objects.filter(from_user_id=user_id, to_user_id=target_id).exists()
        if is_following:
            raise serializers.ValidationError({
                "message": "You already followed this user."
            })

        return attrs


    def create(self, validated_data):
        return Friendship.objects.create(
            from_user_id=validated_data["from_user_id"],
            to_user_id=validated_data["to_user_id"],
        )

