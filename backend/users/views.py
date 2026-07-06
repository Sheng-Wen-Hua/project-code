from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from .models import User
from .serializers import (
    RegisterSerializer, UserProfileSerializer, ChangePasswordSerializer
)
from utils.response import success, error
from utils.permissions import IsAdmin
from django.db import IntegrityError
from django.core.paginator import Paginator, EmptyPage
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import check_password

class RegisterView(APIView):
    """用户注册（公开接口）"""
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'code': 200,
                'message': '注册成功',
                'data': UserProfileSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'code': 400,
            'message': '注册失败',
            'data': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return success(data=serializer.data)

    def put(self, request):
        user = request.user
        data = request.data

        # 允许修改用户名
        if 'username' in data and data['username'] != user.username:
            # 检查新用户名是否已被其他用户占用
            if User.objects.filter(username=data['username']).exclude(user_id=user.user_id).exists():
                return error(message="用户名已被占用", code=400)
            user.username = data['username']

        # 其他字段
        if 'real_name' in data:
            user.real_name = data['real_name']
        if 'gender' in data:
            user.gender = data['gender']
        if 'phone' in data:
            user.phone = data['phone']

        user.save()
        return success(data=UserProfileSerializer(user).data, message="更新成功")

class ChangePasswordView(APIView):
    """修改密码"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return error(message="参数错误", data=serializer.errors, code=400)

        user = request.user
        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']

        # 验证原密码
        if not user.check_password(old_password):
            return error(message="原密码错误", code=400)

        # 修改密码
        user.set_password(new_password)
        user.save()
        return success(message="密码修改成功，请重新登录")

class AdminUserListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        users = User.objects.all().order_by('-created_at')
        
        # 搜索
        search = request.query_params.get('search')
        if search:
            users = users.filter(Q(username__icontains=search) | Q(student_id__icontains=search))
        
        # 角色筛选（0=学生，2=管理员）
        role = request.query_params.get('role')
        if role is not None:
            users = users.filter(role=role)
        
        # 分页
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(users, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            return error(message="页码无效", code=400)
        
        serializer = UserProfileSerializer(page, many=True)
        return success(data={
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size),
            'results': serializer.data
        })

    def post(self, request):
        """管理员创建用户（只能创建学生或管理员，默认密码123456）"""
        data = request.data
        role = data.get('role')
        # 只允许角色 0（学生）或 2（管理员）
        if role not in [0, 2]:
            return error(message="只能创建学生或管理员角色", code=400)
        
        # 检查学号、用户名是否已存在
        if User.objects.filter(student_id=data.get('student_id')).exists():
            return error(message="学号已存在", code=400)
        if User.objects.filter(username=data.get('username')).exists():
            return error(message="用户名已存在", code=400)
        
        # 创建用户，密码固定为 123456
        user = User.objects.create(
            student_id=data['student_id'],
            username=data['username'],
            password='123456',
            real_name=data.get('real_name', ''),
            role=role,
            status=1
        )
        serializer = UserProfileSerializer(user)
        return success(data=serializer.data, message="用户创建成功")


class AdminUserStatusView(APIView):
    """管理员禁用/启用用户"""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request, user_id):
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return error(message="用户不存在", code=404)

        user.status = 0 if user.status == 1 else 1
        user.save()
        return success(message=f"用户已{'禁用' if user.status == 0 else '启用'}")


class AdminResetPasswordView(APIView):
    """管理员重置用户密码为 123456（明文）"""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request, user_id):
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return error(message="用户不存在", code=404)
        user.password = '123456'
        user.save()
        return success(message="密码已重置为 123456")


class AdminDeleteUserView(APIView):
    """管理员删除用户"""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def delete(self, request, user_id):
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return error(message="用户不存在", code=404)
        user.delete()
        return success(message="用户已删除")