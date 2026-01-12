from django.contrib import admin
from .models import PasswordResetRequest, AdminNotification

class PasswordResetRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'request_time', 'is_reset_allowed']

class AdminNotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'created_at']

admin.site.register(PasswordResetRequest, PasswordResetRequestAdmin)
admin.site.register(AdminNotification, AdminNotificationAdmin)
