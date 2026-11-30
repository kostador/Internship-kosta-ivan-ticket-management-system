from rest_framework import serializers
from . models import User
from rest_framework.authtoken.serializers import AuthTokenSerializer


class UserSerializer(serializers.ModelSerializer):

    class Meta:

        model = User

        fields = ('id', 'username', 'email', 'password', 'role')

        extra_kwargs = {
            "password": {"write_only": True}, #Prevents the password from being included in API responses.
            "role": {"read_only": True}, #Prevents users from assigning themselves an Admin role.
        }

    #Hashes the password before saving the new user.
    def create(self, validated_data):

        password = validated_data.pop('password')

        user = User(**validated_data)

        user.set_password(password)

        user.save()

        return user


class LoginSerializer(AuthTokenSerializer):
    password = serializers.CharField(style={'input_type': 'password'},trim_whitespace=False,write_only=True)
