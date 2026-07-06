from django.urls import path
from . import views

urlpatterns = [
    path('', views.ActivityListCreateView.as_view()),
    path('<int:pk>/', views.ActivityDetailView.as_view()),
    path('<int:pk>/enroll/', views.EnrollActivityView.as_view()),
    path('<int:pk>/cancel/', views.CancelEnrollView.as_view()),
    path('<int:pk>/generate-code/', views.GenerateCheckinCodeView.as_view()),
    path('<int:pk>/checkin/', views.CheckinView.as_view()),
    path('results/', views.ActivityResultView.as_view()),
    path('results/<int:pk>/', views.ActivityResultView.as_view()),
    path('my/', views.MyActivitiesView.as_view()), 
    path('my-club/', views.MyClubActivitiesView.as_view(), name='my_club_activities'),
    path('<int:pk>/enrollments/', views.ActivityEnrollmentsView.as_view()),
    path('<int:activity_id>/manual-checkin/<int:user_id>/', views.ManualCheckinView.as_view()),
    path('my-club/results/', views.MyClubActivityResultsView.as_view()),
    path('my-club/finished/', views.MyClubFinishedActivitiesView.as_view()),
]