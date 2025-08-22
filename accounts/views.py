from django.shortcuts import render
from rest_framework.views import APIView, Response
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView
from rest_framework import status
from .serializers import LoginSerializer
from rest_framework.generics import GenericAPIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, login as auth_login




def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {

        "code": status.HTTP_200_OK,
        "msg": "Ok",
        'access_token': str(refresh.access_token),
    }




class LoginAPI(GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request):
        try:
            data = request.data
            #serializer = LoginSerializer(data=data)
            serializer = self.get_serializer(data=data)

            if serializer.is_valid():
                username = serializer.validated_data["username"]
                password = serializer.validated_data["password"]

                user = authenticate(request, username=username, password=password)

                data = get_tokens_for_user(user)

                return Response(data, status=status.HTTP_200_OK)

            else:
                return Response({'detail': 'Invalid credentials', 'status': status.HTTP_401_UNAUTHORIZED},
                                status=status.HTTP_401_UNAUTHORIZED)


        except Exception as e:
            print(e)

        return Response({'status': status.HTTP_404_NOT_FOUND}, status=status.HTTP_404_NOT_FOUND)


