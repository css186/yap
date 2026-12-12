from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from rest_framework import exceptions, serializers
from rest_framework.fields import DjangoValidationError

# Add charset validator
username_charset_validator = RegexValidator(
    regex=r"^[A-Za-z0-9_]+\Z",
    message="Username may only contains ASCII letters, numbers, and underscores.",
    code="invalid_charset",
)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")

class UserSerializerForPosts(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username")

class UserSerializerForFriendships(UserSerializerForPosts):
    pass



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
    username = serializers.CharField(
        max_length=20, 
        min_length=6,
        validators=[username_charset_validator],
    )
    password = serializers.CharField(
        max_length=128, 
        min_length=8,
        write_only=True,
        trim_whitespace=False,
    )
    
    email = serializers.EmailField()

    class Meta:
        model = User
        fields = ("username", "email", "password")

    # validate() and create() must be rewritten because
    # the default version is not enough.

    # Add username and email validation
    def validate_username(self, username):
        normalized_username = username.lower()
        if normalized_username.isdigit():
            raise serializers.ValidationError({
                "message": "Username cannot be entirely numeric."
            })
        return normalized_username

    def validate_email(self, email):
        return email.lower()
    
    # Will be invoked when is_valid() is called
    def validate(self, attrs):
        username = attrs["username"]
        email = attrs["email"]
        # Check existence in DB with ORM
        if User.objects.filter(username=username.lower()).exists():
            raise exceptions.ValidationError({
                "username": "This username already exists."
            })

        if User.objects.filter(email=email.lower()).exists():
            raise exceptions.ValidationError({
                "email": "This email address already exists."
            })

        # Validate password using setting.AUTH_PASSWORD_VALIDATORS
        user = User(username=username, email=email)
        try:
            validate_password(attrs["password"], user=user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({
                "password": list(e.messages)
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
