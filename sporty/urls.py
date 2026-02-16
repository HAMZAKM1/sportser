from django.urls import path
from . import views

urlpatterns = [
    # =======================
    # AUTHENTICATION
    # =======================
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # =======================
    # DASHBOARD
    # =======================
    path('', views.dashboard, name='dashboard'),

    # =======================
    # PROFILE
    # =======================
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # =======================
    # MATCHES
    # =======================
    path('matches/', views.match_list, name='match_list'),
    path('matches/create/', views.create_match, name='create_match'),
    path('matches/<int:match_id>/', views.match_detail, name='match_detail'),
    path('matches/<int:match_id>/join/', views.join_match, name='join_match'),
    path('matches/<int:match_id>/leave/', views.leave_match, name='leave_match'),

    # =======================
    # GROUNDS
    # =======================
    path('grounds/', views.ground_list, name='ground_list'),
    path('grounds/<int:ground_id>/', views.ground_detail, name='ground_detail'),
    path('grounds/<int:ground_id>/book/', views.book_ground, name='book_ground'),
    
    # =======================
    # BUDDY SYSTEM
    # =======================
    path('buddy/send/<int:user_id>/', views.send_buddy_request, name='send_buddy_request'),
    path('buddy/accept/<int:request_id>/', views.accept_buddy_request, name='accept_buddy_request'),
    path('buddy/reject/<int:request_id>/', views.reject_buddy_request, name='reject_buddy_request'),

    # =======================
    # CHAT
    # =======================
    path('chat/<int:user_id>/', views.chat, name='chat'),
    path('buddies/', views.buddies_list, name='buddies_list'),
    path('buddies/remove/<int:buddy_id>/', views.remove_buddy, name='remove_buddy'),

]
