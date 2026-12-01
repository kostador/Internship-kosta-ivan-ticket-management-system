from rest_framework import generics
from .models import User
from .serializers import UserSerializer
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.permissions import IsAuthenticated,AllowAny
from drf_spectacular.utils import extend_schema
from .serializers import LoginSerializer

# Handles new user registration.
class RegisterView(generics.CreateAPIView):

    queryset = User.objects.all()

    serializer_class = UserSerializer

    permission_classes = []

    authentication_classes = []

#Handles user logout and invalidates the authentication token
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Logout",
        description="Invalidates the authentication token of the current user.",
        responses={200: dict},
    )

    def post(self,request):
        Token.objects.filter(user=request.user).delete()

        return Response({"detail":"Successfully logged out."},
                        status=status.HTTP_200_OK
                        )

#Handles user login and applies rate limiting.
class LoginView(ObtainAuthToken):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'