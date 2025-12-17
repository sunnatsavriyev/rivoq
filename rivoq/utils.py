
import random
from django.core.mail import send_mail

def generate_otp():
    return str(random.randint(100000, 999999))

def send_otp_email(email, code):
    send_mail(
        subject="Tasdiqlash kodi",
        message=f"Sizning tasdiqlash kodingiz: {code}",
        from_email="noreply@yourdomain.com",
        recipient_list=[email],
    )
