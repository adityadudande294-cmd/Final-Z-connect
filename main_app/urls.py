from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/student/', views.register_student, name='register_student'),
    path('register/alumni/', views.register_alumni, name='register_alumni'),

    # Core Features
    path('home/', views.home, name='home'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    
    # Networking
    path('network/', views.my_network, name='my_network'),
    path('send-request/<int:user_id>/', views.send_request, name='send_request'),
    path('manage-request/<int:request_id>/<str:action>/', views.manage_request, name='manage_request'),
    
    # Messaging (Naya)
    path('chat/<int:receiver_id>/', views.chat_view, name='chat_view'),

    # Details
    path('alumni/<int:pk>/', views.alumni_detail, name='alumni_detail'),
    path('student/<int:pk>/', views.student_detail, name='student_detail'),
    path('mentorship/schedule/', views.schedule_mentorship, name='schedule_mentorship'),
]