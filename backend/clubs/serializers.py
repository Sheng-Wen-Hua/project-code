from rest_framework import serializers
from .models import Club, ClubMember
from users.models import User   # 新增导入

# 新增：社长信息序列化器（嵌套）
class PresidentSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['user_id', 'username', 'real_name', 'gender', 'phone']

class ClubSerializer(serializers.ModelSerializer):
    president_name = serializers.CharField(source='president.real_name', read_only=True)
    member_count = serializers.SerializerMethodField()
    president = PresidentSerializer(read_only=True)   # 覆盖原有字段，输出嵌套对象

    class Meta:
        model = Club
        fields = ['club_id', 'club_name', 'type', 'introduction',
                  'president', 'president_name', 'status', 'created_at', 'member_count']
        read_only_fields = ['president', 'status', 'created_at']

    def get_member_count(self, obj):
        return ClubMember.objects.filter(club=obj, status=1).count()

# ClubMemberSerializer 保持不变
class ClubMemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    real_name = serializers.CharField(source='user.real_name', read_only=True)
    student_id = serializers.CharField(source='user.student_id', read_only=True)

    class Meta:
        model = ClubMember
        fields = ['member_id', 'user', 'username', 'real_name', 'student_id',
                  'club', 'role', 'join_time', 'status']
        read_only_fields = ['user', 'club', 'join_time']