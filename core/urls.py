from django.urls import path
from . import views
from .views import CustomLoginView
from django.contrib.auth import views as auth_views
from django.conf.urls.static import static
from django.conf import settings




urlpatterns = [
    # Main 
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Dashboard Profile
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('upload-profile-picture/', views.upload_profile_picture, name='upload_profile_picture'),
    
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Password Reset
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='core/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='core/password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='core/password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='core/password_reset_complete.html'), name='password_reset_complete'),

    # Scholarship Info
    path('scholarships/', views.scholarship_list, name='scholarship_list'),
    path('scholarships/<int:scholarship_id>/', views.scholarship_detail, name='scholarship_detail'),

    # Scholarship Application
    path('scholarships/<int:scholarship_id>/apply/', views.apply_scholarship, name='apply_scholarship'),
    path('my-applications/', views.my_applications, name='my_applications'),

    # Document Upload
    path('applications/<int:application_id>/upload-documents/', views.upload_documents, name='upload_documents'),
    path('applications/<int:application_id>/documents/', views.application_documents, name='application_documents'),

    # Admin 
    path('admin-applications/', views.admin_applications, name='admin_applications'),
    path('admin-applications/<int:application_id>/', views.admin_application_detail, name='admin_application_detail'),
    path('admin-applications/<int:application_id>/update-status/', views.update_application_status, name='update_application_status'),
    path('admin-applications/<int:application_id>/download-documents/', views.download_application_documents, name='download_application_documents'),
<<<<<<< HEAD
    path('admin-scholarships/', views.admin_scholarships, name='admin_scholarships'),
    path('admin-scholarships/create/', views.create_scholarship, name='create_scholarship'),
=======
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37

    # CSV Reports
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
    path('reports/export/csv/', views.export_applications_csv, name='export_applications_csv'),

    # Messages
    path('messages/submit/', views.submit_message, name='submit_message'),
    path('my-messages/', views.my_messages, name='my_messages'),

    path('admin-messages/', views.admin_messages, name='admin_messages'),
    path('admin-messages/<int:message_id>/', views.admin_message_detail, name='admin_message_detail'),
    path('admin-messages/<int:message_id>/update-status/', views.update_message_status, name='update_message_status'),

    # Scholarship Recommendations
    path('recommended-scholarships/', views.recommended_scholarships, name='recommended_scholarships'),

    # Notifications
    path('my-notifications/', views.my_notifications, name='my_notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_as_read, name='mark_notification_as_read'),

    # Announcements
    path('announcements/', views.announcements_list, name='announcements_list'),
    path('admin-announcements/', views.admin_announcements, name='admin_announcements'),
    path('admin-announcements/create/', views.create_announcement, name='create_announcement'),
    path('admin-announcements/<int:announcement_id>/edit/', views.edit_announcement, name='edit_announcement'),
] 
