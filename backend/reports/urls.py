from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.DashboardStatsView.as_view()),
    path('summary/', views.ReportSummaryView.as_view()),
    path('member-participation/', views.MemberParticipationView.as_view()),
    path('participation/', views.MemberParticipationView.as_view(), name='member_participation'),
    path('summary/', views.ReportSummaryView.as_view(), name='report_summary'),
]