from django.contrib import admin
from .models import AlumniProfile, StudentProfile, MentorshipSession, Connection, Notification

# --- 1. YE HAI MAGIC FUNCTION (Approve Action) ---
def approve_users(modeladmin, request, queryset):
    for profile in queryset:
        if not profile.is_approved:
            profile.is_approved = True
            profile.save()
            
            # Notification bhejo
            Notification.objects.create(
                user=profile.user, # User ko notify karein
                message=f"🎉 Congratulations {profile.full_name}! Your account is Approved. You can now Login."
            )
approve_users.short_description = "✅ Approve Selected Users"

# --- 2. ADMIN CONFIGURATION ---
class AlumniAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'stream', 'passing_year', 'is_approved')
    list_filter = ('is_approved', 'stream')
    actions = [approve_users]  # <--- Ye line zaroori hai button dikhane ke liye

class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'stream', 'passing_year', 'is_approved')
    list_filter = ('is_approved', 'stream')
    actions = [approve_users]  # <--- Ye line zaroori hai button dikhane ke liye

# --- 3. REGISTER MODELS ---
admin.site.register(AlumniProfile, AlumniAdmin)
admin.site.register(StudentProfile, StudentAdmin)
admin.site.register(MentorshipSession)
admin.site.register(Connection)
admin.site.register(Notification)