from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import StudentProfile
from .models import UploadedDocument, StudentMessage, Announcement
from django.contrib.auth.forms import AuthenticationForm



class StudentRegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            'student_number',
            'course',
            'year_level',
            'gpa',
            'contact_number',
            'address',
        ]


class UploadedDocumentForm(forms.ModelForm):
    class Meta:
        model = UploadedDocument
        fields = ['file']


class StudentMessageForm(forms.ModelForm):
    class Meta:
        model = StudentMessage
        fields = ['message_type', 'subject', 'body']


class AdminMessageResponseForm(forms.ModelForm):
    class Meta:
        model = StudentMessage
        fields = ['status', 'admin_response']


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'body', 'is_active']

class CustomAuthenticationForm(AuthenticationForm):
    """Login form with Remember Me - matches existing login.html styling"""
    
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'remember-checkbox',
            'id': 'remember_me'
        }),
        label='Remember me'
    )
    
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Username',
            'autocomplete': 'username',
            'id': 'username'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Password',
            'autocomplete': 'current-password',
            'id': 'password'
        })
    )
