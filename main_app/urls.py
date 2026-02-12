from django.urls import path
from . import views

urlpatterns = [
    # Login aur Logout zaroori hain
    path('login/', views.login_view, name='login'),  # <--- YE LINE SABSE ZAROORI HAI
    path('logout/', views.logout_view, name='logout'),

    path('', views.home, name='home'),
    
    path('register/student/', views.register_student, name='register_student'),
    path('register/alumni/', views.register_alumni, name='register_alumni'),
    
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('mentorship/', views.schedule_mentorship, name='schedule_mentorship'),
    path('connect/<int:user_id>/', views.send_request, name='send_request'),
    path('alumni/<int:pk>/', views.alumni_detail, name='alumni_detail'),
    path('student/<int:pk>/', views.student_detail, name='student_detail'),
    path('chatbot-api/', views.chatbot_response, name='chatbot_api'),
    path('network/', views.my_network, name='my_network'),
    path('network/manage/<int:request_id>/<str:action>/', views.manage_request, name='manage_request'),
]