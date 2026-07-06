from rest_framework import serializers
from .models import User
from django.contrib.auth.hashers import make_password 

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    phone = serializers.CharField(required=False, allow_blank=True)
    gender = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['student_id', 'username', 'password', 'real_name', 'phone', 'gender', 'role']

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("用户名已存在")
        return value

    def validate_student_id(self, value):
        if User.objects.filter(student_id=value).exists():
            raise serializers.ValidationError("学号已存在")
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create(
            student_id=validated_data['student_id'],
            username=validated_data['username'],
            real_name=validated_data.get('real_name', ''),
            phone=validated_data.get('phone', ''),
            gender=validated_data.get('gender', ''),
            role=validated_data.get('role', 0),
            status=1
        )
        user.set_password(password)
        user.save()
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['user_id', 'student_id', 'username', 'real_name', 'role', 'status', 'created_at','gender' ,'phone']
        read_only_fields = ['user_id', 'student_id', 'username', 'role', 'status', 'created_at']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=6)