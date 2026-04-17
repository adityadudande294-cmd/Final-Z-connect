from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import (
    AlumniProfile, StudentProfile, MentorshipSession, 
    Connection, Notification, EventBanner, Post, DirectMessage
)
from .forms import UserRegisterForm, AlumniProfileForm, StudentProfileForm, MentorshipForm

# --- HELPER FUNCTIONS ---
def is_user_approved(user):
    if user.is_superuser:
        return True
    if hasattr(user, 'alumniprofile'):
        return user.alumniprofile.is_approved
    elif hasattr(user, 'studentprofile'):
        return user.studentprofile.is_approved
    return False

def get_user_profile(user):
    if hasattr(user, 'alumniprofile'): 
        return user.alumniprofile
    elif hasattr(user, 'studentprofile'): 
        return user.studentprofile
    return None

# --- 1. LOGIN LOGIC ---
def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('/admin/')
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_superuser:
                login(request, user)
                return redirect('/admin/')
            
            if not is_user_approved(user):
                messages.error(request, "❌ Pending Approval. Contact Admin.")
                return render(request, 'main_app/login.html', {'form': form})
            
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'main_app/login.html', {'form': form})

# --- 2. LOGOUT ---
def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('login')

# --- 3. HOME PAGE (Updated with Banner & Feed) ---
@login_required(login_url='login')
def home(request):
    if request.user.is_superuser:
        return redirect('/admin/')

    user_profile = get_user_profile(request.user)
    
    # Post Creation Logic (LinkedIn-style)
    if request.method == 'POST' and 'post_content' in request.POST:
        content = request.POST.get('post_content')
        image = request.FILES.get('post_image')
        if content:
            Post.objects.create(author=request.user, content=content, image=image)
            messages.success(request, "Post shared successfully!")
            return redirect('home')

    # Data Fetching
    banners = EventBanner.objects.filter(is_active=True).order_by('-created_at')
    posts = Post.objects.all().order_by('-created_at')
    
    # Existing Filters
    stream = request.GET.get('stream')
    year = request.GET.get('year')
    alumni_list = AlumniProfile.objects.filter(is_approved=True)
    student_list = StudentProfile.objects.filter(is_approved=True)
    
    if stream:
        alumni_list = alumni_list.filter(stream=stream)
        student_list = student_list.filter(stream=stream)
    if year:
        alumni_list = alumni_list.filter(passing_year=year)
        student_list = student_list.filter(passing_year=year)

    notifications = Notification.objects.filter(user=request.user, is_read=False)[:5]
    mentorship_updates = MentorshipSession.objects.filter(is_approved=True)
    connection_count = Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)) & Q(status='accepted')
    ).count()

    return render(request, 'main_app/home.html', {
        'profile': user_profile,
        'banners': banners,
        'posts': posts,
        'notifications': notifications,
        'alumni_list': alumni_list,
        'student_list': student_list,
        'mentorship_updates': mentorship_updates,
        'connection_count': connection_count,
        'selected_stream': stream,
        'selected_year': year
    })

# --- 4. NEW: MESSAGING LOGIC ---
@login_required
def chat_view(request, receiver_id):
    receiver = get_object_or_404(User, id=receiver_id)
    if request.method == 'POST':
        content = request.POST.get('message_content')
        if content:
            DirectMessage.objects.create(sender=request.user, receiver=receiver, content=content)
            return redirect('chat_view', receiver_id=receiver_id)

    messages_history = DirectMessage.objects.filter(
        (Q(sender=request.user) & Q(receiver=receiver)) | 
        (Q(sender=receiver) & Q(receiver=request.user))
    ).order_by('timestamp')
    
    return render(request, 'main_app/chat.html', {
        'receiver': receiver,
        'chat_messages': messages_history
    })

# --- 5. REGISTRATION (Student/Alumni) ---
def register_student(request):
    if request.method == 'POST':
        u_form = UserRegisterForm(request.POST)
        p_form = StudentProfileForm(request.POST, request.FILES)
        if u_form.is_valid() and p_form.is_valid():
            user = u_form.save(commit=False)
            user.set_password(u_form.cleaned_data['password'])
            user.save()
            profile = p_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, "Registered! Awaiting Admin Approval.")
            return redirect('login')
    else:
        u_form = UserRegisterForm()
        p_form = StudentProfileForm()
    return render(request, 'main_app/register_student.html', {'u_form': u_form, 'p_form': p_form})

def register_alumni(request):
    if request.method == 'POST':
        u_form = UserRegisterForm(request.POST)
        p_form = AlumniProfileForm(request.POST, request.FILES)
        if u_form.is_valid() and p_form.is_valid():
            user = u_form.save(commit=False)
            user.set_password(u_form.cleaned_data['password'])
            user.save()
            profile = p_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, "Registered! Awaiting Admin Approval.")
            return redirect('login')
    else:
        u_form = UserRegisterForm()
        p_form = AlumniProfileForm()
    return render(request, 'main_app/register_alumni.html', {'u_form': u_form, 'p_form': p_form})

# --- 6. REMAINING FEATURES (Edit, Networking, Mentorship) ---
@login_required
def edit_profile(request):
    user_profile = get_user_profile(request.user)
    FormClass = AlumniProfileForm if isinstance(user_profile, AlumniProfile) else StudentProfileForm
    
    if request.method == 'POST':
        form = FormClass(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile Updated!")
            return redirect('home')
    else:
        form = FormClass(instance=user_profile)
    return render(request, 'main_app/edit_profile.html', {'form': form})

@login_required
def send_request(request, user_id):
    receiver = get_object_or_404(User, id=user_id)
    if request.user != receiver:
        Connection.objects.get_or_create(sender=request.user, receiver=receiver, status='pending')
        messages.success(request, "Request Sent!")
    return redirect('home')

@login_required
def my_network(request):
    received_requests = Connection.objects.filter(receiver=request.user, status='pending')
    my_connections = Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)) & Q(status='accepted')
    )
    return render(request, 'main_app/my_network.html', {
        'received_requests': received_requests,
        'my_connections': my_connections
    })

@login_required
def manage_request(request, request_id, action):
    connection = get_object_or_404(Connection, id=request_id)
    if action == 'accept':
        connection.status = 'accepted'
        connection.save()
    elif action == 'reject':
        connection.delete()
    return redirect('my_network')

@login_required
def schedule_mentorship(request):
    if request.method == 'POST':
        form = MentorshipForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            if hasattr(request.user, 'alumniprofile'):
                session.mentor = request.user.alumniprofile
            session.save()
            return redirect('home')
    else:
        form = MentorshipForm()
    return render(request, 'main_app/schedule_mentorship.html', {'form': form})

def alumni_detail(request, pk):
    profile = get_object_or_404(AlumniProfile, pk=pk)
    return render(request, 'main_app/alumni_detail.html', {'profile': profile})

def student_detail(request, pk):
    profile = get_object_or_404(StudentProfile, pk=pk)
    return render(request, 'main_app/student_detail.html', {'profile': profile})

def chatbot_response(request):
    return JsonResponse({'response': "ZIRI at your service!"})