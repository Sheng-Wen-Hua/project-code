from django.contrib.auth.backends import BaseBackend
from users.models import User
from django.contrib.auth.hashers import check_password

class SimpleAuthBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            user = User.objects.get(username=username, status=1)
            if user.check_password(password):   # 使用 check_password
                return user
        except User.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None