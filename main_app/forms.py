from django import forms
from django.contrib.auth.models import User
from .models import AlumniProfile, StudentProfile, MentorshipSession

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password', 'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email', 'class': 'form-control'}))
    class Meta:
        model = User
        fields = ['username', 'email', 'password']

# --- ALUMNI FORM (Updated) ---
class AlumniProfileForm(forms.ModelForm):
    class Meta:
        model = AlumniProfile
        exclude = ['user', 'is_approved']
        fields = [
            'full_name', 'profile_image', 'zprn', 'stream', 'passing_year',
            'current_job_company', 'current_job_title', 'year_of_experience', 'salary_package',
            'mobile_number', 'linkedin_id', 'about'
        ]
        widgets = {
            'passing_year': forms.NumberInput(attrs={'placeholder': 'e.g. 2024'}),
            'salary_package': forms.TextInput(attrs={'placeholder': 'e.g. 12 LPA'}),
            'year_of_experience': forms.NumberInput(attrs={'placeholder': 'e.g. 3'}),
            'about': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us about yourself...'}),
        }

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        exclude = ['user', 'is_approved']
        widgets = {
            'passing_year': forms.NumberInput(attrs={'placeholder': 'Batch Year'}),
            'about': forms.Textarea(attrs={'rows': 3}),
        }

class MentorshipForm(forms.ModelForm):
    class Meta:
        model = MentorshipSession
        exclude = ['is_approved']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'}), 'time': forms.TimeInput(attrs={'type': 'time'})}
    
    def __init__(self, *args, **kwargs):
        super(MentorshipForm, self).__init__(*args, **kwargs)
        self.fields['mentor'].queryset = AlumniProfile.objects.filter(is_approved=True)