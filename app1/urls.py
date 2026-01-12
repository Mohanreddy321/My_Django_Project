from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import reset_password_in_login

urlpatterns = [
    #path('admin/', admin.site.urls),
    path('view_students/', views.view_students, name='view_students'),
    path('add_student/', views.add_student, name='add_student'),  # Add Student form
    path('admin-login/', views.admin_login, name='admin_login'),
    path('user-login/', views.user_login, name='user_login'),
   
    path('admin-notifications/', views.admin_notifications, name='admin_notifications'),
    path('password-reset-requests/', views.password_reset_requests, name='password_reset_requests'),
    # Authentication routes
    path('login/', views.login_view, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('signup/', views.signup_view, name='signup'),

    path('reset-password-in-login/<int:user_id>/', reset_password_in_login, name='reset_password_in_login'),
    # Password reset routes
    path('forgot-password/', views.forgot_password_request, name='forgot_password'),
    path('reset-password/', views.user_reset_password, name='reset_password'),

    # Home after login
    path('home/', views.homeDisplay, name='home'),

    # Admin-specific routes (for admin to manage password resets)
    path('admin-remove-password/<int:user_id>/', views.admin_remove_password, name='admin_remove_password'),
]

