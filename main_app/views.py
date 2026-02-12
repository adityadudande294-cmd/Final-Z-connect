from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.models import User
from .models import AlumniProfile, StudentProfile, MentorshipSession, Connection, Notification
from .forms import UserRegisterForm, AlumniProfileForm, StudentProfileForm, MentorshipForm

# --- HELPER FUNCTIONS ---
def is_user_approved(user):
    if hasattr(user, 'alumniprofile'):
        return user.alumniprofile.is_approved
    elif hasattr(user, 'studentprofile'):
        return user.studentprofile.is_approved
    return False

def get_user_profile(user):
    if hasattr(user, 'alumniprofile'): return user.alumniprofile
    elif hasattr(user, 'studentprofile'): return user.studentprofile
    return None

# --- 1. LOGIN LOGIC ---
def login_view(request):
    # Agar user pehle se login hai
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('/admin/')
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            
            # Admin Login Check
            if user.is_superuser:
                login(request, user)
                return redirect('/admin/')
            
            # Normal User Approval Check
            if not is_user_approved(user):
                messages.error(request, "❌ Account Pending Approval. Contact Admin.")
                return redirect('login')
            
            # Login Success
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'main_app/login.html', {'form': form})

# --- 2. LOGOUT ---
def logout_view(request):
    logout(request)
    return redirect('login')

# --- 3. HOME PAGE ---
@login_required(login_url='login')
def home(request):
    if request.user.is_superuser:
        return redirect('/admin/')

    user_profile = get_user_profile(request.user)
    
    # Double Check Approval
    if not is_user_approved(request.user):
        logout(request)
        return redirect('login')

    # Filters
    stream = request.GET.get('stream')
    year = request.GET.get('year')

    # Data Fetching
    alumni_list = AlumniProfile.objects.filter(is_approved=True)
    student_list = StudentProfile.objects.filter(is_approved=True)
    
    if stream:
        alumni_list = alumni_list.filter(stream=stream)
        student_list = student_list.filter(stream=stream)
    if year:
        alumni_list = alumni_list.filter(passing_year=year)
        student_list = student_list.filter(passing_year=year)

    # Notifications & Updates
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')[:5]
    mentorship_updates = MentorshipSession.objects.filter(is_approved=True).order_by('date')
    connection_count = Connection.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)) & Q(status='accepted')
    ).count()

    return render(request, 'main_app/home.html', {
        'profile': user_profile,
        'notifications': notifications,
        'alumni_list': alumni_list,
        'student_list': student_list,
        'mentorship_updates': mentorship_updates,
        'connection_count': connection_count,
        'selected_stream': stream,
        'selected_year': year
    })

# --- 4. REGISTRATION ---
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
            profile.is_approved = False
            profile.save()
            messages.success(request, "Registration Successful! Wait for Admin Approval.")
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
            profile.is_approved = False
            profile.save()
            messages.success(request, "Registration Successful! Wait for Admin Approval.")
            return redirect('login')
    else:
        u_form = UserRegisterForm()
        p_form = AlumniProfileForm()
    return render(request, 'main_app/register_alumni.html', {'u_form': u_form, 'p_form': p_form})

# --- 5. EDIT PROFILE ---
@login_required
def edit_profile(request):
    user = request.user
    if hasattr(user, 'alumniprofile'):
        instance = user.alumniprofile
        FormClass = AlumniProfileForm
    elif hasattr(user, 'studentprofile'):
        instance = user.studentprofile
        FormClass = StudentProfileForm
    else:
        messages.warning(request, "Admin profile cannot be edited here.")
        return redirect('home')
    
    if request.method == 'POST':
        form = FormClass(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile Updated!")
            return redirect('home')
    else:
        form = FormClass(instance=instance)
    return render(request, 'main_app/edit_profile.html', {'form': form})

# --- 6. OTHER FEATURES ---
@login_required
def send_request(request, user_id):
    receiver = get_object_or_404(User, id=user_id)
    if request.user != receiver:
        if not Connection.objects.filter(sender=request.user, receiver=receiver).exists():
            Connection.objects.create(sender=request.user, receiver=receiver, status='pending')
            messages.success(request, "Request Sent!")
    return redirect('home')

@login_required
def schedule_mentorship(request):
    if request.method == 'POST':
        form = MentorshipForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Session Requested! Wait for Approval.")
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

from django.http import JsonResponse
def chatbot_response(request):
    return JsonResponse({'response': "I am ZIRI. How can I help?"})
# --- NEW: MY NETWORK & REQUESTS ---

@login_required
def my_network(request):
    # Wo requests jo mujhe aayi hain (Received & Pending)
    received_requests = Connection.objects.filter(receiver=request.user, status='pending')
    
    # Wo dost jo ban chuke hain (Accepted)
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
    
    # Security: Sirf receiver hi accept/reject kar sakta hai
    if request.user != connection.receiver:
        return redirect('home')
        
    if action == 'accept':
        connection.status = 'accepted'
        connection.save()
        messages.success(request, f"You are now connected with {connection.sender.username}!")
    elif action == 'reject':
        connection.delete()
        messages.info(request, "Request ignored.")
        
    return redirect('my_network')