from django.contrib.auth import (
    authenticate as django_authenticate,
)
from django.contrib.auth import (
    login as django_login,
)
from django.contrib.auth import (
    logout as django_logout,
)
from django.contrib.auth.models import User
from rest_framework import permissions, viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from accounts.api.serializers import LoginSerializer, SignupSerializer, UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited
    """
    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)


class AccountViewSet(viewsets.ViewSet):
    """
    API endpoint for user authentication
    """
    permission_classes = (AllowAny, )

    @action(methods=["GET"], detail=False)
    def login_status(self, request):
        data = {
            "has_logged_in": request.user.is_authenticated,
            "ip": request.META["REMOTE_ADDR"],
        }
        if request.user.is_authenticated:
            data["user"] = UserSerializer(request.user).data
        return Response(data, status=status.HTTP_200_OK)

    @action(methods=["POST"], detail=False)
    def logout(self, request):
        django_logout(request)
        return Response({"success": True}, status=status.HTTP_200_OK)

    @action(methods=["POST"], detail=False)
    def login(self, request):
        # Get username and password from request
        serializer = LoginSerializer(data=request.data)
        # Error handling
        if not serializer.is_valid():
            return Response({
                "success": False,
                "message": "Invalid input.",
                "errors": serializer.errors,
            }, status=status.HTTP_400_BAD_REQUEST)

        # It's better to get data from serializer
        # because it already passed data validation
        # This line prevent IDE error
        assert isinstance(serializer.validated_data, dict)
        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        
        # Authenticate user
        user = django_authenticate(username=username, password=password)
        if not user or user.is_anonymous:
            return Response({
                "success": False,
                "message": "Username or password does not match."
            }, status=status.HTTP_400_BAD_REQUEST)

        django_login(request, user)
        
        return Response({
            "success": True,
            "user": UserSerializer(user).data,
        }, status=status.HTTP_200_OK)

    @action(methods=["POST"], detail=False)
    def signup(self, request):
        """
        User can user `username`, `email`, and `password` to signup for accounts
        """
        # # Bad Implementation
        # username = request.data.get("username")
        # if not username:
        #     return Response("username required.", status=400)
        # password = request.data.get("password")
        # if not password:
        #     return Response("password required.", status=400)
        # if User.objects.filter(username=username).exists():
        #     return Response("User already exists.", status=400)

        # It is more elegant to validate data using the serializer
        serializer = SignupSerializer(data=request.data)

        # Validation errors are caught here
        if not serializer.is_valid():
            return Response({
                "success": False,
                "message": "Invalid input.",
                "errors": serializer.errors,
            }, status=status.HTTP_400_BAD_REQUEST)

        # Create a user instance by save()
        user = serializer.save()

        # Login
        django_login(request, user)
        return Response({
            "success": True,
            "user": UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
