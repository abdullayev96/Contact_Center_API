from django.shortcuts import render

# Create your views here.
from .serializers import *
from rest_framework.views import APIView, Response
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, GenericAPIView
from rest_framework import status
from rest_framework import filters
from .CreditBalance import *
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from datetime import datetime
from soft.CreditProcuring import *
from soft.CreditMain import *
from soft.CreditGraphic import *
from django.conf import settings
from pathlib import Path
from datetime import datetime
import json
import os
from drf_spectacular.utils import extend_schema, OpenApiExample

from rest_framework.decorators import permission_classes, authentication_classes

from django.http import StreamingHttpResponse, JsonResponse
from rest_framework.decorators import api_view

from drf_spectacular.utils import extend_schema, OpenApiResponse
from typing import List



import logging
logger = logging.getLogger(__name__)



logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("api_requests.log"),
        logging.StreamHandler()
    ]
)



######  1---CreditBalance

class CreditBalanceAPI(GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    #queryset = CheckLoanStatus.objects.all()
    serializer_class = CreditBalanceSerializer

    @extend_schema(
        request=CreditBalanceSerializer,
        examples=[
            OpenApiExample(
                name="To‘liq ma’lumot",
                value={
                      "d_from": "01.01.2025",
                      "dep_id": "0",
                      "id": "0"
                      },
                summary="To‘liq sanali misol",
                description="Bu misolda barcha maydonlar to‘ldirilgan."
            ),
            OpenApiExample(
                name="Minimal ma’lumot",
                value={
                      "d_from": "",
                      "dep_id": "3158",
                      "id": "14449018"
                      },

                summary="Sanasiz minimal misol",
                description="Faqat majburiy maydonlar keltirilgan holat."
            ),
        ]
    )
    def post(self, request):
        try:
            data = request.data
            DFROM = data.get('d_from')
            DEP_ID = data.get('dep_id')
            ID = data.get('id')

            # print(DFROM, DEP_ID, ID)

            serializer = self.get_serializer(data=data)
            if serializer.is_valid():
                serializer.save()

                account_info = CreditBalance(DFROM, DEP_ID, ID)
                account_info_balance = self.serialize_dates(account_info)
                #print(account_info_balance)

                logger.info(f"Successfully processed BalanceAPI: ")
                return Response({
                    "is_success": True,
                    "result_code": status.HTTP_200_OK,
                    "message": "Successfully",
                    "data":  account_info_balance
                }, status=status.HTTP_200_OK)

            logger.warning(f"Validation error: {serializer.errors}")
            return Response({"status": status.HTTP_400_BAD_REQUEST,
                             "message": "try again It is wrong ",
                             "data": serializer.errors},
                            status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Error processing request: {e}", exc_info=True)
            return Response({"status": status.HTTP_404_NOT_FOUND},
                        status=status.HTTP_404_NOT_FOUND)


    def serialize_dates(self, data):
        if isinstance(data, dict):
            return {key: self.serialize_dates(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self.serialize_dates(item) for item in data]
        elif isinstance(data, datetime):
            return data.strftime('%d.%m.%Y')
        else:
            return data

