from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
class EmailOTP(models.Model):
    email = models.EmailField()
    code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.created_at + timezone.timedelta(minutes=5)



User = get_user_model()

class UserDevice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    device_id = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)