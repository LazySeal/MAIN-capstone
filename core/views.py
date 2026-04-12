from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from django.db.models import Q
import csv
import os
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from datetime import timedelta
<<<<<<< HEAD
from .forms import StudentRegisterForm, StudentProfileForm, UploadedDocumentForm, StudentMessage, StudentMessageForm, AdminMessageResponseForm, AnnouncementForm, ScholarshipForm
from .models import Notification, StudentProfile, Scholarship, Requirement, Application, UploadedDocument, ApplicationStatusHistory, StudentMessage, Announcement
=======
from .forms import StudentRegisterForm, StudentProfileForm, UploadedDocumentForm, StudentMessage, StudentMessageForm, AdminMessageResponseForm, AnnouncementForm
from .models import Notification, StudentProfile, Scholarship, Application, UploadedDocument, ApplicationStatusHistory, StudentMessage, Announcement
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
import zipfile
from django.http import HttpResponse

class CustomLoginView(LoginView):
    """Custom login view with Remember Me functionality"""
    
    template_name = 'core/login.html'
    
    def get_form_class(self):
        """Use custom form if available, otherwise use default"""
        try:
            from .forms import CustomAuthenticationForm
            return CustomAuthenticationForm
        except ImportError:
            from django.contrib.auth.forms import AuthenticationForm
            return AuthenticationForm
    
    def form_valid(self, form):
        """Handle successful login and Remember Me checkbox"""
        
        # Call parent's form_valid to perform normal login
        response = super().form_valid(form)
        
        # Check if Remember Me checkbox was selected
        if hasattr(form, 'cleaned_data') and form.cleaned_data.get('remember_me'):
            # Set session to expire in 30 days
            self.request.session.set_expiry(timedelta(days=30))
        else:
            # Default: session expires when browser closes
            self.request.session.set_expiry(0)
        
        # Save the session
        self.request.session.save()
        
        return response


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def home(request):
    return render(request, 'core/home.html')


def register(request):
    if request.method == 'POST':
        user_form = StudentRegisterForm(request.POST)
        profile_form = StudentProfileForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save()
            StudentProfile.objects.create(
                user=user,
                student_number=profile_form.cleaned_data['student_number'],
                course=profile_form.cleaned_data['course'],
                year_level=profile_form.cleaned_data['year_level'],
                gpa=profile_form.cleaned_data['gpa'],
                contact_number=profile_form.cleaned_data['contact_number'],
                address=profile_form.cleaned_data['address'],
            )
            login(request, user)
            return redirect('dashboard')
    else:
        user_form = StudentRegisterForm()
        profile_form = StudentProfileForm()

    return render(request, 'core/register.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })


# Students Views

@login_required
def dashboard(request):
    profile = StudentProfile.objects.filter(user=request.user).first()
    return render(request, 'core/dashboard.html', {'profile': profile})


@login_required
def edit_profile(request):
    if request.method == 'POST':
        try:
            profile = request.user.studentprofile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)

        # User fields
        request.user.first_name = request.POST.get('first_name', '').strip()
        request.user.last_name  = request.POST.get('last_name', '').strip()
        request.user.email      = request.POST.get('email', '').strip()
        request.user.save()

        profile.course         = request.POST.get('course', '').strip()
        profile.year_level     = request.POST.get('year_level', profile.year_level)
        profile.student_number = request.POST.get('student_number', '').strip()
        profile.gpa            = request.POST.get('gpa', profile.gpa)

        profile.contact_number = request.POST.get('contact_number', '').strip()
        profile.address        = request.POST.get('address', '').strip()
        profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('dashboard')

    return redirect('dashboard')


@login_required
def upload_profile_picture(request):
    """Handle profile picture upload via AJAX"""
    if request.method == 'POST' and request.FILES.get('profile_picture'):
        try:
            profile = request.user.studentprofile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        
        file = request.FILES['profile_picture']
        
        # Validate file type
        valid_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if file.content_type not in valid_types:
            return JsonResponse({
                'success': False,
                'message': 'Only JPEG, PNG, GIF, and WebP images are allowed.'
            }, status=400)
        
        # Validate file size (max 5MB)
        if file.size > 5 * 1024 * 1024:
            return JsonResponse({
                'success': False,
                'message': 'File size must be less than 5MB.'
            }, status=400)
        
        # Delete old profile picture if exists
        if profile.profile_picture:
            if os.path.isfile(profile.profile_picture.path):
                os.remove(profile.profile_picture.path)
        
        # Save new profile picture
        profile.profile_picture = file
        profile.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Profile picture updated successfully!',
            'image_url': profile.profile_picture.url
        })
    
    return JsonResponse({
        'success': False,
        'message': 'No file provided.'
    }, status=400)


@login_required
def scholarship_list(request):
    scholarships = Scholarship.objects.all().order_by('deadline')

    keyword = request.GET.get('keyword', '').strip()
    status = request.GET.get('status', '').strip()

    if keyword:
        scholarships = scholarships.filter(title__icontains=keyword)

    if status == 'open':
        scholarships = [sch for sch in scholarships if sch.is_open()]
    elif status == 'closed':
        scholarships = [sch for sch in scholarships if sch.is_closed()]

    return render(request, 'core/scholarship_list.html', {
        'scholarships': scholarships,
        'keyword': keyword,
        'status': status,
    })


@login_required
def scholarship_detail(request, scholarship_id):
    scholarship = get_object_or_404(Scholarship, id=scholarship_id)
<<<<<<< HEAD
    profile = StudentProfile.objects.filter(user=request.user).first()
    application = None
    uploaded_requirement_ids = set()
    requirements = list(scholarship.requirements.all())

    if profile:
        application = Application.objects.filter(
            student=profile,
            scholarship=scholarship
        ).first()
        if application:
            uploaded_requirement_ids = set(
                application.documents.values_list('requirement_id', flat=True)
            )

    return render(request, 'core/scholarship_detail.html', {
        'scholarship': scholarship,
        'requirements': requirements,
        'application': application,
        'uploaded_requirement_ids': uploaded_requirement_ids,
=======
    return render(request, 'core/scholarship_detail.html', {
        'scholarship': scholarship
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
    })

@login_required
def apply_scholarship(request, scholarship_id):
    if request.method != 'POST':
        return redirect('scholarship_detail', scholarship_id=scholarship_id)

    scholarship = get_object_or_404(Scholarship, id=scholarship_id)
    profile = StudentProfile.objects.filter(user=request.user).first()

    if not profile:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('scholarship_detail', scholarship_id=scholarship.id)

    if scholarship.is_closed():
        messages.error(request, 'This scholarship is already closed. You can no longer apply.')
        return redirect('scholarship_detail', scholarship_id=scholarship.id)

    existing_application = Application.objects.filter(
        student=profile,
        scholarship=scholarship
    ).first()

    if existing_application:
<<<<<<< HEAD
        messages.warning(request, 'You already applied to this scholarship. Continue uploading your requirements below.')
        return redirect('upload_documents', application_id=existing_application.id)
=======
        messages.warning(request, 'You have already applied to this scholarship.')
        return redirect('scholarship_detail', scholarship_id=scholarship.id)
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37

    if profile.gpa > scholarship.min_gpa:
        messages.error(request, 'You are not eligible because your GPA does not meet the scholarship requirement.')
        return redirect('scholarship_detail', scholarship_id=scholarship.id)

<<<<<<< HEAD
    application = Application.objects.create(
=======
    Application.objects.create(
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
        student=profile,
        scholarship=scholarship,
        status='Pending'
    )

<<<<<<< HEAD
    if scholarship.requirements.exists():
        messages.success(request, 'Application submitted successfully. Please upload your required documents to complete it.')
        return redirect('upload_documents', application_id=application.id)

    messages.success(request, 'Your application has been submitted successfully.')
    return redirect('my_applications')
=======
    messages.success(request, 'Your application has been submitted successfully.')
    return redirect('dashboard')
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37


@login_required
def my_applications(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    applications = Application.objects.filter(student=profile).order_by('-applied_at')

    return render(request, 'core/my_applications.html', {
        'applications': applications
    })

@login_required
def upload_documents(request, application_id):
    profile = get_object_or_404(StudentProfile, user=request.user)
    application = get_object_or_404(Application, id=application_id, student=profile)

<<<<<<< HEAD
    requirements = list(application.scholarship.requirements.all())

    if request.method == 'POST':
        uploaded_any = False

=======
    requirements = application.scholarship.requirements.all()

    if request.method == 'POST':
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
        for requirement in requirements:
            file = request.FILES.get(f'requirement_{requirement.id}')

            if file:
<<<<<<< HEAD
                uploaded_any = True
=======
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
                existing_document = UploadedDocument.objects.filter(
                    application=application,
                    requirement=requirement
                ).first()

                if existing_document:
<<<<<<< HEAD
                    if existing_document.file and os.path.isfile(existing_document.file.path):
                        os.remove(existing_document.file.path)
=======
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
                    existing_document.file = file
                    existing_document.save()
                else:
                    UploadedDocument.objects.create(
                        application=application,
                        requirement=requirement,
                        file=file
                    )

<<<<<<< HEAD
        if not uploaded_any:
            messages.warning(request, 'Choose at least one file before clicking save.')
            return redirect('upload_documents', application_id=application.id)

        if application.is_complete():
            messages.success(request, 'All required documents have been uploaded successfully.')
        else:
            messages.success(request, 'Documents saved. Upload the remaining requirements to complete your application.')

        return redirect('upload_documents', application_id=application.id)
=======
        messages.success(request, 'Documents uploaded successfully.')
        return redirect('my_applications')
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37

    uploaded_documents = UploadedDocument.objects.filter(application=application)

    uploaded_map = {}
    for doc in uploaded_documents:
        uploaded_map[doc.requirement_id] = doc

<<<<<<< HEAD
    requirement_rows = [
        {
            'requirement': requirement,
            'document': uploaded_map.get(requirement.id),
        }
        for requirement in requirements
    ]

    return render(request, 'core/upload_documents.html', {
        'application': application,
        'requirements': requirements,
        'requirement_rows': requirement_rows,
=======
    return render(request, 'core/upload_documents.html', {
        'application': application,
        'requirements': requirements,
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
        'uploaded_map': uploaded_map,
    })


@login_required
def application_documents(request, application_id):
    profile = get_object_or_404(StudentProfile, user=request.user)
    application = get_object_or_404(Application, id=application_id, student=profile)
    documents = UploadedDocument.objects.filter(application=application)

    return render(request, 'core/application_documents.html', {
        'application': application,
        'documents': documents,
    })


# Admin Views

@admin_required
def admin_applications(request):
    applications = Application.objects.select_related(
        'student__user',
        'scholarship'
    ).order_by('-applied_at')

    status = request.GET.get('status', '').strip()
    scholarship_id = request.GET.get('scholarship', '').strip()
    completeness = request.GET.get('completeness', '').strip()
    search = request.GET.get('search', '').strip()

    if status:
        applications = applications.filter(status=status)

    if scholarship_id:
        applications = applications.filter(scholarship_id=scholarship_id)

    if search:
        applications = applications.filter(
            Q(student__user__username__icontains=search) |
            Q(student__student_number__icontains=search)
        )

    applications = applications.order_by('-applied_at')

    if completeness == 'complete':
        applications = [app for app in applications if app.is_complete()]
    elif completeness == 'incomplete':
        applications = [app for app in applications if not app.is_complete()]
    else:
        applications = list(applications)
<<<<<<< HEAD
=======
    
    for app in applications:
        total = app.total_requirements
        uploaded = app.uploaded_requirements_count
        app.doc_pct = int((uploaded / total) * 100) if total else 0
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37


    scholarships = Scholarship.objects.all().order_by('title')

    return render(request, 'core/admin_applications.html', {
        'applications': applications,
        'scholarships': scholarships,
        'selected_status': status,
        'selected_scholarship': scholarship_id,
        'selected_completeness': completeness,
        'search': search,
    })


@admin_required
def admin_application_detail(request, application_id):
    application = get_object_or_404(
        Application.objects.select_related('student__user', 'scholarship'),
        id=application_id
)
<<<<<<< HEAD

=======
    total = application.total_requirements
    uploaded = application.uploaded_requirements_count
    application.doc_pct = int((uploaded / total) * 100) if total else 0
    
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
    documents = UploadedDocument.objects.filter(application=application)
    history = application.status_history.select_related('changed_by').order_by('-changed_at')

    return render(request, 'core/admin_application_detail.html', {
        'application': application,
        'documents': documents,
        'history': history,
        'status_choices': Application.STATUS_CHOICES,
    })


@admin_required
def update_application_status(request, application_id):
    application = get_object_or_404(Application, id=application_id)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid_statuses = [choice[0] for choice in Application.STATUS_CHOICES]

        if new_status in valid_statuses:
            if new_status == 'Approved' and not application.is_complete():
                messages.error(request, 'This application cannot be approved because required documents are still missing.')
                return redirect('admin_application_detail', application_id=application.id)

            old_status = application.status

            if old_status != new_status:
                application.status = new_status
                application.save()

                ApplicationStatusHistory.objects.create(
                    application=application,
                    old_status=old_status,
                    new_status=new_status,
                    changed_by=request.user
                )

                Notification.objects.create(
                    student=application.student,
                    title='Application Status Updated',
                    message=(
                        f'Your application for "{application.scholarship.title}" '
                        f'was updated from {old_status} to {new_status}.'
                    )
                )

                messages.success(request, 'Application status updated successfully.')
            else:
                messages.warning(request, 'The selected status is the same as the current status.')

    return redirect('admin_application_detail', application_id=application.id)


# CSV Report Views

@admin_required
def reports_dashboard(request):
    applications = Application.objects.select_related('student__user', 'scholarship')

    total_applications = applications.count()
    pending_count = applications.filter(status='Pending').count()
    approved_count = applications.filter(status='Approved').count()
    rejected_count = applications.filter(status='Rejected').count()
    claimed_count = applications.filter(status='Claimed').count()
    complete_count = sum(1 for application in applications if application.is_complete())
    incomplete_count = total_applications - complete_count
    scholarships = Scholarship.objects.all().order_by('title')

    return render(request, 'core/reports_dashboard.html', {
        'total_applications': total_applications,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'claimed_count': claimed_count,
        'complete_count': complete_count,
        'incomplete_count': incomplete_count,
        'scholarships': scholarships,
    })


@admin_required
def export_applications_csv(request):
    applications = Application.objects.select_related('student__user', 'scholarship').order_by('-applied_at')

    status = request.GET.get('status', '').strip()
    scholarship_id = request.GET.get('scholarship', '').strip()
    completeness = request.GET.get('completeness', '').strip()
    search = request.GET.get('search', '').strip()

    if status:
        applications = applications.filter(status=status)

    if scholarship_id:
        applications = applications.filter(scholarship_id=scholarship_id)

    if search:
        applications = applications.filter(
            Q(student__user__username__icontains=search) |
            Q(student__student_number__icontains=search)
        )

    if completeness == 'complete':
        applications = [app for app in applications if app.is_complete()]
    elif completeness == 'incomplete':
        applications = [app for app in applications if not app.is_complete()]

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="applications_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Student Username',
        'Student Number',
        'Course',
        'Year Level',
        'GPA',
        'Scholarship',
        'Status',
        'Documents Complete',
        'Date Applied',
    ])

    for application in applications:
        writer.writerow([
            application.student.user.username,
            application.student.student_number,
            application.student.course,
            application.student.year_level,
            application.student.gpa,
            application.scholarship.title,
            application.status,
            'Yes' if application.is_complete() else 'No',
            application.applied_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])

    return response


# Message Views

@login_required
def submit_message(request):
    profile = StudentProfile.objects.filter(user=request.user).first()

    if not profile:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = StudentMessageForm(request.POST)
        if form.is_valid():
            student_message = form.save(commit=False)
            student_message.student = profile
            student_message.save()
            messages.success(request, 'Your message has been submitted successfully.')
            return redirect('my_messages')
    else:
        form = StudentMessageForm()

    return render(request, 'core/submit_message.html', {'form': form})


@login_required
def my_messages(request):
    profile = StudentProfile.objects.filter(user=request.user).first()

    if not profile:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('dashboard')

    student_messages = StudentMessage.objects.filter(student=profile).order_by('-created_at')

    return render(request, 'core/my_messages.html', {
        'student_messages': student_messages
    })


@admin_required
def admin_messages(request):
    student_messages = StudentMessage.objects.select_related('student__user').order_by('-created_at')

    message_type = request.GET.get('message_type', '').strip()
    status = request.GET.get('status', '').strip()
    search = request.GET.get('search', '').strip()

    if message_type:
        student_messages = student_messages.filter(message_type=message_type)

    if status:
        student_messages = student_messages.filter(status=status)

    if search:
        student_messages = student_messages.filter(
            Q(student__user__username__icontains=search) |
            Q(student__student_number__icontains=search) |
            Q(subject__icontains=search)
        )

    return render(request, 'core/admin_messages.html', {
        'student_messages': student_messages,
        'selected_type': message_type,
        'selected_status': status,
        'search': search,
    })


@admin_required
def admin_message_detail(request, message_id):
    student_message = get_object_or_404(
        StudentMessage.objects.select_related('student__user'),
        id=message_id
    )

    form = AdminMessageResponseForm(instance=student_message)

    return render(request, 'core/admin_message_detail.html', {
        'student_message': student_message,
        'form': form,
    })


@admin_required
def update_message_status(request, message_id):
    student_message = get_object_or_404(StudentMessage, id=message_id)

    if request.method == 'POST':
        form = AdminMessageResponseForm(request.POST, instance=student_message)

        if form.is_valid():
            updated_message = form.save(commit=False)

            response_text = form.cleaned_data.get('admin_response', '').strip()
            new_status = form.cleaned_data.get('status')

            if new_status == 'Resolved' and not response_text:
                messages.error(request, 'A response is required before marking this message as resolved.')
                return redirect('admin_message_detail', message_id=student_message.id)

            if response_text:
                updated_message.responded_by = request.user
                updated_message.responded_at = timezone.now()

            updated_message.save()

            Notification.objects.create(
                student=student_message.student,
                title='Message Response Updated',
                message=(
                    f'Your {student_message.message_type.lower()} titled '
                    f'"{student_message.subject}" has been updated. '
                    f'Current status: {updated_message.status}.'
                )
            )

            messages.success(request, 'Message response updated successfully.')

    return redirect('admin_message_detail', message_id=student_message.id)

@login_required
def recommended_scholarships(request):
    profile = StudentProfile.objects.filter(user=request.user).first()

    if not profile:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('dashboard')

    recommendations = profile.recommended_scholarships()

    return render(request, 'core/recommended_scholarships.html', {
        'recommendations': recommendations,
        'profile': profile,
    })


# Notification Views

@login_required
def my_notifications(request):
    profile = StudentProfile.objects.filter(user=request.user).first()

    if not profile:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('dashboard')

    notifications = Notification.objects.filter(student=profile).order_by('-created_at')

    return render(request, 'core/my_notifications.html', {
        'notifications': notifications
    })


@login_required
def mark_notification_as_read(request, notification_id):
    profile = StudentProfile.objects.filter(user=request.user).first()

    if not profile:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('dashboard')

    notification = get_object_or_404(Notification, id=notification_id, student=profile)
    notification.is_read = True
    notification.save()

    return redirect('my_notifications')



# Announcement Views

@login_required
def announcements_list(request):
    announcements = Announcement.objects.filter(is_active=True).order_by('-created_at')

    return render(request, 'core/announcements_list.html', {
        'announcements': announcements
    })


@admin_required
def admin_announcements(request):
    announcements = Announcement.objects.select_related('created_by').order_by('-created_at')
    
    active_count = announcements.filter(is_active=True).count()
    inactive_count = announcements.filter(is_active=False).count()

    return render(request, 'core/admin_announcements.html', {
        'announcements': announcements,
        'active_count': active_count,
        'inactive_count': inactive_count,
    })


@admin_required
<<<<<<< HEAD
def admin_scholarships(request):
    scholarships = list(
        Scholarship.objects.prefetch_related('requirements').order_by('deadline', 'title')
    )

    return render(request, 'core/admin_scholarships.html', {
        'scholarships': scholarships,
        'open_count': sum(1 for scholarship in scholarships if scholarship.is_open()),
    })


@admin_required
def create_scholarship(request):
    if request.method == 'POST':
        form = ScholarshipForm(request.POST)
        if form.is_valid():
            requirement_names = form.cleaned_data.pop('requirements')
            scholarship = form.save()

            for requirement_name in requirement_names:
                Requirement.objects.create(
                    scholarship=scholarship,
                    name=requirement_name
                )

            messages.success(request, 'Scholarship created successfully and is now available for students.')
            return redirect('admin_scholarships')
    else:
        form = ScholarshipForm()

    return render(request, 'core/create_scholarship.html', {
        'form': form,
    })


@admin_required
=======
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
def create_announcement(request):
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()
            messages.success(request, 'Announcement created successfully.')
            return redirect('admin_announcements')
    else:
        form = AnnouncementForm()

    return render(request, 'core/create_announcement.html', {
        'form': form
    })


@admin_required
def edit_announcement(request, announcement_id):
    announcement = get_object_or_404(Announcement, id=announcement_id)

    if request.method == 'POST':
        form = AnnouncementForm(request.POST, instance=announcement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Announcement updated successfully.')
            return redirect('admin_announcements')
    else:
        form = AnnouncementForm(instance=announcement)

    return render(request, 'core/edit_announcement.html', {
        'form': form,
        'announcement': announcement,
    })

@admin_required
def download_application_documents(request, application_id):
    application = get_object_or_404(Application, id=application_id)
    documents = UploadedDocument.objects.filter(application=application)

    response = HttpResponse(content_type='application/zip')
    response['Content-Disposition'] = f'attachment; filename="documents_{application.student.student_number}.zip"'

    with zipfile.ZipFile(response, 'w') as zf:
        for document in documents:
            zf.write(document.file.path, document.requirement.name + '_' + document.file.name.split('/')[-1])

<<<<<<< HEAD
    return response
=======
    return response
>>>>>>> fdc5c03f51e1207a1109e86a0257287044781f37
