from rest_framework import serializers
from .models import Activity, Enroll, ActivityResult

class ActivitySerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source='club.club_name', read_only=True)
    
    class Meta:
        model = Activity
        fields = '__all__'
        read_only_fields = ['activity_id', 'current_participants', 'created_at']

class EnrollSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Enroll
        fields = '__all__'

class ActivityResultSerializer(serializers.ModelSerializer):
    activity_title = serializers.CharField(source='activity.title', read_only=True)
    club_name = serializers.CharField(source='activity.club.club_name', read_only=True)
    activity_id = serializers.IntegerField(source='activity.activity_id', read_only=True)

    class Meta:
        model = ActivityResult
        fields = ['result_id', 'activity_id', 'activity_title', 'club_name', 'content', 'image_url', 'upload_time']