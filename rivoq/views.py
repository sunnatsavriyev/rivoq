from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import EmailOTP, UserDevice
from .utils import generate_otp, send_otp_email
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
User = get_user_model()

class SendOTPView(APIView):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email'],
            properties={'email': openapi.Schema(type=openapi.TYPE_STRING)}
        ),
        responses={200: 'Kod emailga yuborildi'}
    )
    def post(self, request):
        email = request.data.get("email")
        code = generate_otp()
        EmailOTP.objects.create(email=email, code=code)
        send_otp_email(email, code)
        return Response({"message": "Kod emailga yuborildi"})


class VerifyOTPView(APIView):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email','code'],
            properties={
                'email': openapi.Schema(type=openapi.TYPE_STRING),
                'code': openapi.Schema(type=openapi.TYPE_STRING),
            }
        ),
        responses={200: 'Kod tasdiqlandi'}
    )
    def post(self, request):
        email = request.data.get("email")
        code = request.data.get("code")
        otp = EmailOTP.objects.filter(email=email, code=code, is_verified=False).last()
        if not otp:
            return Response({"error": "Kod noto‘g‘ri"}, status=400)
        if otp.is_expired():
            return Response({"error": "Kod eskirgan"}, status=400)
        otp.is_verified = True
        otp.save()
        return Response({"message": "Kod tasdiqlandi"})


class RegisterView(APIView):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email','first_name','last_name','password','password2'],
            properties={
                'email': openapi.Schema(type=openapi.TYPE_STRING),
                'first_name': openapi.Schema(type=openapi.TYPE_STRING),
                'last_name': openapi.Schema(type=openapi.TYPE_STRING),
                'password': openapi.Schema(type=openapi.TYPE_STRING),
                'password2': openapi.Schema(type=openapi.TYPE_STRING),
            }
        ),
        responses={200: 'User yaratildi'}
    )
    def post(self, request):
        email = request.data.get("email")
        first_name = request.data.get("first_name")
        last_name = request.data.get("last_name")
        password = request.data.get("password")
        password2 = request.data.get("password2")
        if password != password2:
            return Response({"error": "Parollar mos emas"}, status=400)
        if User.objects.filter(username=email).exists():
            return Response({"error": "Bu email bilan user mavjud"}, status=400)
        otp = EmailOTP.objects.filter(email=email, is_verified=True).last()
        if not otp:
            return Response({"error": "Email tasdiqlanmagan"}, status=400)
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        return Response({"message": "User muvaffaqiyatli yaratildi"})




class CustomTokenObtainView(APIView):
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email', 'password', 'device_id'],
            properties={
                'email': openapi.Schema(type=openapi.TYPE_STRING),
                'password': openapi.Schema(type=openapi.TYPE_STRING),
                'device_id': openapi.Schema(type=openapi.TYPE_STRING),
            }
        ),
        responses={200: 'Token berildi'}
    )
    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")
        device_id = request.data.get("device_id")

        user = authenticate(username=email, password=password)
        if not user:
            return Response({"error": "Email yoki parol noto‘g‘ri"}, status=400)

        devices = UserDevice.objects.filter(user=user)
        if devices.count() >= 2:
            return Response(
                {"error": "Faqat 2 ta qurilmaga ruxsat berilgan"},
                status=403
            )

        UserDevice.objects.get_or_create(
            user=user,
            device_id=device_id
        )

        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        })
