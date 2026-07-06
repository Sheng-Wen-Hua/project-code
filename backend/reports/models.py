from django.db import models
from users.models import User

class SysLog(models.Model):
    log_id = models.BigAutoField(primary_key=True)
    operator = models.ForeignKey(User, on_delete=models.CASCADE, db_column='operator_id')
    operation_type = models.CharField(max_length=50)
    content = models.CharField(max_length=500)
    ip_address = models.CharField(max_length=50)
    operation_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'sys_log'