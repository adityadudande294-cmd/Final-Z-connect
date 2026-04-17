from django.contrib import admin
from .models import (
    Notification, AlumniProfile, StudentProfile, 
    Connection, MentorshipSession, EventBanner, 
    Post, DirectMessage
)

# --- Admin Header Customization ---
admin.site.site_header = "ZIBACAR Z-Connect Admin"
admin.site.site_title = "Z-Connect Portal"
admin.site.index_title = "Welcome to Management Dashboard"

# --- 1. STUDENT DATA RECORDS (Book Icon Style) ---
@admin.register(StudentProfile)
class StudentAdmin(admin.ModelAdmin):
    # Icon logic (for SimpleUI users)
    icon = 'fas fa-book' 
    
    list_display = ('full_name', 'zprn', 'stream', 'passing_year', 'is_approved')
    # Year-wise filter yahan se 2009, 2022, 2026 choose karne ka option dega
    list_filter = ('passing_year', 'stream', 'is_approved') 
    search_fields = ('full_name', 'zprn', 'user__username')
    list_per_page = 25
    actions = ['approve_students']

    def approve_students(self, request, queryset):
        queryset.update(is_approved=True)
    approve_students.short_description = "Approve selected students"

# --- 2. ALUMNI DATA RECORDS (Book Icon Style) ---
@admin.register(AlumniProfile)
class AlumniAdmin(admin.ModelAdmin):
    icon = 'fas fa-address-book'
    
    list_display = ('full_name', 'current_job_company', 'passing_year', 'stream', 'is_approved')
    # Filtering alumni by graduation year
    list_filter = ('passing_year', 'stream', 'is_approved', 'current_job_company')
    search_fields = ('full_name', 'zprn', 'current_job_company')
    list_per_page = 25
    actions = ['approve_alumni']

    def approve_alumni(self, request, queryset):
        queryset.update(is_approved=True)
    approve_alumni.short_description = "Approve selected alumni"

# --- 3. EVENT BANNER ADMIN ---
@admin.register(EventBanner)
class EventBannerAdmin(admin.ModelAdmin):
    icon = 'fas fa-image'
    list_display = ('title', 'is_active', 'created_at')
    list_editable = ('is_active',)
    search_fields = ('title',)

# --- 4. SOCIAL & FEED ADMIN ---
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    icon = 'fas fa-share-alt'
    list_display = ('author', 'created_at')
    list_filter = ('created_at',)

@admin.register(DirectMessage)
class DirectMessageAdmin(admin.ModelAdmin):
    icon = 'fas fa-comments'
    list_display = ('sender', 'receiver', 'timestamp', 'is_read')

# --- SYSTEM & NETWORKING ---
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'created_at')

@admin.register(Connection)
class ConnectionAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'status')

@admin.register(MentorshipSession)
class MentorshipAdmin(admin.ModelAdmin):
    list_display = ('mentor', 'topic', 'date', 'is_approved')