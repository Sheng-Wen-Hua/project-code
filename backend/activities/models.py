# activities/models.py
from django.db import models
from clubs.models import Club
from users.models import User

class Activity(models.Model):
    activity_id = models.AutoField(primary_key=True)
    club = models.ForeignKey(Club, on_delete=models.CASCADE, db_column='club_id')
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True, null=True)
    event_time = models.DateTimeField()
    location = models.CharField(max_length=200)
    max_participants = models.IntegerField(default=30)
    current_participants = models.IntegerField(default=0)
    checkin_code = models.CharField(max_length=6, blank=True, null=True)
    code_expiry = models.DateTimeField(blank=True, null=True)
    status = models.SmallIntegerField(default=0)  # 0待审核,1可报名,2进行中,3已结束,4已取消
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'activity'

class Enroll(models.Model):
    enroll_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column='user_id')
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, db_column='activity_id')
    checkin_status = models.SmallIntegerField(default=0)  # 0未签到,1已签到
    enroll_time = models.DateTimeField(auto_now_add=True)
    checkin_time = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'enroll'
        unique_together = (('user', 'activity'),)

class CheckIn(models.Model):
    check_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column='user_id')
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, db_column='activity_id')
    check_time = models.DateTimeField(auto_now_add=True)
    check_code = models.CharField(max_length=6)
    status = models.SmallIntegerField(default=1)

    class Meta:
        managed = False
        db_table = 'check_in'

class ActivityResult(models.Model):
    result_id = models.AutoField(primary_key=True)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, db_column='activity_id')
    content = models.TextField(blank=True, null=True)
    image_url = models.CharField(max_length=500, blank=True, null=True)
    upload_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'activity_result'