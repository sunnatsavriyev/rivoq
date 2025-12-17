from django.urls import path
from .views import SendOTPView, VerifyOTPView, RegisterView, CustomTokenObtainView

urlpatterns = [
    path("send-otp/", SendOTPView.as_view()),
    path("verify-otp/", VerifyOTPView.as_view()),
    path("register/", RegisterView.as_view()),
    path("login/", CustomTokenObtainView.as_view()),
]
