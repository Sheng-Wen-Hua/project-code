from django.db import models
from users.models import User

class Club(models.Model):
    club_id = models.AutoField(primary_key=True)
    club_name = models.CharField(max_length=100)
    type = models.CharField(max_length=50, blank=True, null=True)
    introduction = models.TextField(blank=True, null=True)
    president = models.ForeignKey('users.User', on_delete=models.DO_NOTHING, db_column='president_id')
    status = models.IntegerField(default=0)   # 0待审核,1正常,2禁用
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'club'

class ClubMember(models.Model):
    member_id = models.AutoField(primary_key=True)
    user = models.ForeignKey('users.User', on_delete=models.DO_NOTHING, db_column='user_id')
    club = models.ForeignKey(Club, on_delete=models.DO_NOTHING, db_column='club_id')
    role = models.IntegerField(default=0)     # 0普通成员,1副社长,2社长
    leave_time = models.DateTimeField(blank=True, null=True)
    status = models.IntegerField(default=1)   # 0待审核,1在籍,-1已拒绝
    apply_time = models.DateTimeField(blank=True, null=True, verbose_name='申请时间')
    join_time = models.DateTimeField(blank=True, null=True, verbose_name='加入时间')
    class Meta:
        managed = False
        db_table = 'club_member'
        unique_together = (('user', 'club'),)

class ClubApplication(models.Model):
    app_id = models.AutoField(primary_key=True)
    applicant = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='club_applications')
    club_name = models.CharField(max_length=100)
    type = models.CharField(max_length=50, blank=True, null=True)
    introduction = models.TextField(blank=True, null=True)
    status = models.SmallIntegerField(default=0)  # 0待审核,1已通过,2已拒绝
    apply_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'club_application'