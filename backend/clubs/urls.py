from django.urls import path,include
from . import views

urlpatterns = [
    path('', views.ClubListCreateView.as_view()),
    path('<int:club_id>/', views.ClubDetailView.as_view()),
    path('<int:club_id>/join/', views.JoinClubView.as_view()),
    path('<int:club_id>/review/<int:user_id>/<str:action>/', views.ReviewApplicationView.as_view()),
    path('<int:club_id>/leave/', views.LeaveClubView.as_view()),
    # 学生查看成员列表（公开）
    path('<int:club_id>/members/', views.ClubPublicMembersView.as_view()),
    path('<int:club_id>/remove/<int:user_id>/', views.RemoveMemberView.as_view()),
    path('my/', views.MyClubsView.as_view()),
    path('my-applications/', views.MyApplicationsView.as_view()),

    path('president/<int:club_id>/dashboard/', views.PresidentDashboardView.as_view()),
    path('admin/', views.AdminClubsView.as_view()),
    path('admin/<int:club_id>/', views.AdminClubsView.as_view()),
    path('my-managed/', views.MyManagedClubView.as_view()),
    # 社长成员管理（无需 club_id）
    path('members/', views.ClubMembersView.as_view()),
    path('members/<int:member_id>/', views.ClubMembersView.as_view()),
    path('applications/', views.ClubApplicationsView.as_view()),
    path('applications/<int:app_id>/', views.ClubApplicationsView.as_view()),
    path('apply-club/', views.CreateClubApplicationView.as_view()),
    path('admin/club-applications/<int:app_id>/', views.AdminReviewClubApplicationView.as_view()),
    path('admin/club-applications/', views.AdminListClubApplicationsView.as_view()), 
    path('api/users/', include('users.urls')),

    path('admin/manage/', views.AdminClubManageView.as_view()),           # 管理员社团管理（列表、新增）
    path('admin/manage/<int:club_id>/', views.AdminClubManageView.as_view()),  # 删除
    path('admin/applications/', views.AdminClubApplicationListView.as_view()),     # 待审核申请列表
    path('admin/applications/<int:app_id>/', views.AdminReviewClubApplicationView.as_view()),  # 审核
]