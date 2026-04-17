from django.db import models
from django.contrib.auth.models import User

# Options
STREAM_CHOICES = [('MCA', 'MCA'), ('MBA', 'MBA')]
STATUS_CHOICES = [('pending', 'Pending'), ('accepted', 'Accepted')]

# --- 1. NOTIFICATION SYSTEM ---
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.message

# --- 2. ALUMNI PROFILE (Enhanced for Resume & Networking) ---
class AlumniProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    zprn = models.CharField(max_length=20, unique=True)
    stream = models.CharField(max_length=10, choices=STREAM_CHOICES)
    passing_year = models.IntegerField()
    
    # Professional Details
    current_job_company = models.CharField(max_length=100)
    current_job_title = models.CharField(max_length=100)
    year_of_experience = models.IntegerField(default=0)
    salary_package = models.CharField(max_length=50, blank=True, null=True)
    
    # Resume Specific Fields
    skills = models.TextField(help_text="Comma separated skills", blank=True)
    projects = models.TextField(help_text="Brief about your major projects", blank=True)
    referral_available = models.BooleanField(default=False, help_text="Can you refer students?")
    
    linkedin_id = models.URLField(blank=True)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_pics/', default='default.png', blank=True, null=True)
    about = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.full_name

# --- 3. STUDENT PROFILE (Enhanced for Resume) ---
class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    zprn = models.CharField(max_length=20, unique=True)
    stream = models.CharField(max_length=10, choices=STREAM_CHOICES)
    passing_year = models.IntegerField()
    
    # Resume Specific Fields
    skills = models.CharField(max_length=255)
    education_history = models.TextField(help_text="10th, 12th, Graduation details", blank=True)
    projects_done = models.TextField(help_text="Project titles and links", blank=True)
    internships = models.TextField(blank=True)
    
    linkedin_id = models.URLField(blank=True)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_pics/', default='default.png', blank=True, null=True)
    about = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.full_name

# --- 4. CONNECTION & MENTORSHIP ---
class Connection(models.Model):
    sender = models.ForeignKey(User, related_name='sent_requests', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_requests', on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: 
        unique_together = ('sender', 'receiver')

class MentorshipSession(models.Model):
    mentor = models.ForeignKey(AlumniProfile, on_delete=models.CASCADE)
    topic = models.CharField(max_length=200)
    date = models.DateField()
    time = models.TimeField()
    duration = models.CharField(max_length=50, default="1 Hour")
    is_approved = models.BooleanField(default=False)

# --- 5. DYNAMIC EVENT BANNER (Admin Controlled) ---
class EventBanner(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='event_banners/')
    link = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

# --- 6. LINKEDIN-STYLE POSTS ---
class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    image = models.ImageField(upload_to='post_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

# --- 7. MESSAGING SYSTEM ---
class DirectMessage(models.Model):
    sender = models.ForeignKey(User, related_name='messages_sent', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='messages_received', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)