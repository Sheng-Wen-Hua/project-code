from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    student_id = models.CharField(unique=True, max_length=20)
    username = models.CharField(unique=True, max_length=50)
    password = models.CharField(max_length=128)               
    real_name = models.CharField(max_length=20, blank=True, null=True)
    role = models.SmallIntegerField(default=0)                
    status = models.SmallIntegerField(default=1)              
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    USERNAME_FIELD = 'username'               
    REQUIRED_FIELDS = ['student_id', 'real_name']  

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    @property
    def is_active(self):
        """映射 status 字段：1 为激活，0 为禁用"""
        return self.status == 1

    def get_username(self):
        return self.username

    def get_full_name(self):
        return self.real_name or self.username

    def get_short_name(self):
        return self.real_name or self.username

    def __str__(self):
        return self.username

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)
    
    class Meta:
        managed = False
        db_table = 'user'