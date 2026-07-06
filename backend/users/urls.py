from django.urls import path
from . import views

urlpatterns = [
    # 公开接口
    path('register/', views.RegisterView.as_view(), name='register'),
    # 个人中心
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    
    # 管理员接口（注意 reset-password 路由必须放在 <int:user_id>/ 之前）
    path('admin/users/', views.AdminUserListView.as_view(), name='admin_users'),
    path('admin/users/<int:user_id>/reset-password/', views.AdminResetPasswordView.as_view(), name='admin_reset_password'),
    path('admin/users/<int:user_id>/status/', views.AdminUserStatusView.as_view(), name='admin_user_status'),
    path('admin/users/<int:user_id>/', views.AdminDeleteUserView.as_view(), name='admin_delete_user'),
]