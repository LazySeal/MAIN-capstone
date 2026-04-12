from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import StudentProfile
<<<<<<< HEAD
from .models import UploadedDocument, StudentMessage, Announcement, Scholarship
=======
from .models import UploadedDocument, StudentMessage, Announcement
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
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

<<<<<<< HEAD

class ScholarshipForm(forms.ModelForm):
    requirements = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'rows': 6,
            'placeholder': 'Enter one requirement per line\nExample:\nCertificate of Registration\nBarangay Clearance\nValid ID',
        }),
        help_text='Add one required document per line.',
        label='Requirements',
    )

    class Meta:
        model = Scholarship
        fields = ['title', 'description', 'min_gpa', 'deadline']
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['requirements'].initial = '\n'.join(
                self.instance.requirements.values_list('name', flat=True)
            )

    def clean_requirements(self):
        raw_requirements = self.cleaned_data['requirements']
        requirement_names = []
        seen = set()

        for line in raw_requirements.splitlines():
            name = line.strip()
            if not name:
                continue
            key = name.lower()
            if key in seen:
                continue
            seen.add(key)
            requirement_names.append(name)

        if not requirement_names:
            raise forms.ValidationError('Please add at least one requirement.')

        return requirement_names


=======
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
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
