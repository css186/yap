from django.contrib.auth.models import User
from rest_framework import exceptions, serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("username", "email")


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        # If user doesn't exist
        if not User.objects.filter(username=attrs["username"].lower()).exists():
            raise exceptions.ValidationError({
                "username": "User does not exist."
            })
        return attrs


class SignupSerializer(serializers.ModelSerializer):
    username = serializers.CharField(max_length=20, min_length=6)
    password = serializers.CharField(max_length=20, min_length=6)
    email = serializers.EmailField()

    class Meta:
        model = User
        fields = ("username", "email", "password")

    # validate() and create() must be rewritten because
    # the default version is not enough.

    # Will be invoked when is_valid() is called
    def validate(self, attrs):
        # Check existence in DB with ORM
        if User.objects.filter(username=attrs["username"].lower()).exists():
            raise exceptions.ValidationError({
                "message": "This username already exists."
            })

        if User.objects.filter(email=attrs["email"].lower()).exists():
            raise exceptions.ValidationError({
                "message": "This email address already exists."
            })
        return attrs

    # Will be invoked when save() is called
    def create(self, validated_data):
        username = validated_data["username"].lower()
        email = validated_data["email"].lower()
        password = validated_data["password"]

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )
        return user
