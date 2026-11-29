from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response
from accounts.api.serializers import (
    LoginSerializer, 
    UserSerializer,
    SignupSerializer
)
from django.contrib.auth.models import User
from django.contrib.auth import (
    login as django_login,
    logout as django_logout,
    authenticate as django_authenticate,
)

class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited
    """
    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = UserSerializer
    # permission_classes = [permissions.IsAuthenticated]


class AccountViewSet(viewsets.ViewSet):
    """
    API endpoint for user authentication
    """
    serializer_class = SignupSerializer

    @action(methods=["GET"], detail=False)
    def login_status(self, request):
        data = {"has_logged_in": request.user.is_authenticated}
        if request.user.is_authenticated:
            data["user"] = UserSerializer(request.user).data
        return Response(data)

    @action(methods=["POST"], detail=False)
    def logout(self, request):
        django_logout(request)
        return Response({"success": True})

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
            }, status=400)

        # It's better to get data from serializer
        # because it already passed verification
        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        
        # Authenticate user
        user = django_authenticate(username=username, password=password)
        if not user or user.is_anonymous:
            return Response({
                "success": False,
                "message": "Username or password does not match."
            }, status=400)

        django_login(request, user)
        
        return Response({
            "success": True,
            "user": UserSerializer(user).data,
        })

    @action(methods=["POST"], detail=False)
    def signup(self, request):
        serializer = SignupSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "success": False,
                "message": "Invalid input.",
                "errors": serializer.errors,
            }, status=400)

        # Create a user instance by save()
        user = serializer.save()

        # Login
        django_login(request, user)
        return Response({
            "sucess": True,
            "user": UserSerializer(user).data
        }, status=201)
