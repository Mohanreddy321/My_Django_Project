from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from .models import PasswordResetRequest, AdminNotification
from django.utils import timezone
from django.utils.timezone import now
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import LoginForm, SignupForm
from django.contrib.auth.models import User

from django.http import HttpResponse
from django.template import loader
from django.shortcuts import render, redirect
from .models import Student
from .forms import StudentForm

# View to add a student
# View to show all students in a table
def view_students(request):
    students = Student.objects.all()  # Fetch all student records from the database
    return render(request, 'view_students.html', {'students': students})  # Pass student data to the template

# View to add a student
def add_student(request):
    if request.method == 'POST':
        student_name = request.POST.get('student_name')
        registration_number = int(request.POST.get('registration_number'))
        course = request.POST.get('course')
        
        # Create a new student object and save it to the database
        student = Student(
            student_name=student_name,
            registration_number=registration_number,
            course=course
        )
        student.save()  # Save student data

        # Redirect to the view_students page to see the updated list
        return redirect('view_students')

    return render(request, 'add_student.html')  # Display the form if the request is GET

# View to show all students in a table
def view_students(request):
    students = Student.objects.all()
    return render(request, 'home.html', {'students': students, 'show_students': True})

# Home view to load the page with both options
def home(request):
    return render(request, 'home.html')

def admin_login(request):
    if request.method == 'POST':
        # Handle admin login logic here
        pass
    return render(request, 'admin_login.html')

def user_login(request):
    if request.method == 'POST':
        # Handle user login logic here
        pass
    return render(request, 'user_login.html')

def admin_notifications(request):
    # Static example notifications. Replace these with actual data as needed.
    notifications = [
        {"user": "john_doe", "message": "Requested password reset", "created_at": "2024-09-09 10:00:00"},
        {"user": "jane_smith", "message": "Requested password reset", "created_at": "2024-09-09 11:30:00"},
        {"user": "alice_jones", "message": "Requested password reset", "created_at": "2024-09-09 12:45:00"},
    ]

    # Load the HTML template
    template = loader.get_template('admin_notifications.html')

    # Render the template with static data
    context = {'notifications': notifications}
    return HttpResponse(template.render(context, request))

def password_reset_requests(request):
    # Static example reset requests. Replace these with actual data as needed.
    reset_requests = [
        {"user": "john_doe", "request_time": "2024-09-09 10:00:00"},
        {"user": "jane_smith", "request_time": "2024-09-09 11:30:00"},
        {"user": "alice_jones", "request_time": "2024-09-09 12:45:00"},
    ]

    # Load the HTML template
    template = loader.get_template('password_reset_requests.html')

    # Render the template with static data
    context = {'reset_requests': reset_requests}
    return HttpResponse(template.render(context, request))


# Login view
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()

            # Check if there is a password reset request that is still active
            try:
                reset_request = PasswordResetRequest.objects.get(user=user)
            except PasswordResetRequest.DoesNotExist:
                reset_request = None
            
            # If there's an active password reset request, redirect to reset page
            if reset_request and reset_request.is_reset_allowed:
                messages.warning(request, "You need to reset your password.")
                return redirect('reset_password_in_login', user_id=user.id)  # Pass user_id

            # Otherwise, proceed with login
            login(request, user)
            messages.success(request, "Login successful.")
            return redirect('home')  # Redirect to home after login
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})


# Logout view
def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')

# Home view (for logged-in users)
@login_required
def homeDisplay(request):
    return render(request, "home.html")

# Signup view
def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, "Signup successful. Please log in.")
            return redirect('login')
        else:
            messages.error(request, "Signup failed. Please correct the errors.")
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})

def forgot_password_request(request):
    if request.method == "POST":
        username = request.POST.get('username')
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, "User does not exist.")
            return redirect('forgot_password')
        
        # Create password reset request
        PasswordResetRequest.objects.create(user=user)
        
        # Notify admin
        AdminNotification.objects.create(
            user=user,
            message=f"{user.username} requested a password reset."
        )
        
        messages.success(request, "Password reset request submitted. Admin will respond.")
        return redirect('login')
    return render(request, 'forgot_password.html')

def admin_remove_password(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    # Remove user's old password
    user.set_password(None)
    user.save()
    
    # Update reset request and notify the user
    reset_request = get_object_or_404(PasswordResetRequest, user=user)
    reset_request.allow_reset()

    messages.success(request, f"Password for {user.username} removed. User can reset after 10 minutes.")
    return redirect('admin_dashboard')

def user_reset_password(request):
    if request.method == "POST":
        username = request.POST.get('username')
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, "User does not exist.")
            return redirect('reset_password')
        
        # Check if the user is allowed to reset the password
        reset_request = get_object_or_404(PasswordResetRequest, user=user)
        
        if not reset_request.is_reset_allowed:
            messages.error(request, "You cannot reset the password yet.")
            return redirect('reset_password')
        
        if user.check_password(old_password):
            if new_password == confirm_password:
                user.set_password(new_password)
                user.save()

                # Mark the reset request as completed
                reset_request.delete()  # Optionally, you can mark it as completed instead of deleting it

                update_session_auth_hash(request, user)
                messages.success(request, "Password reset successfully.")
                return redirect('login')  # Redirect to login page
            else:
                messages.error(request, "Passwords do not match.")
        else:
            messages.error(request, "Old password is incorrect.")
    return render(request, 'reset_password.html')

def reset_password_in_login(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # Check if the passwords match
        if new_password == confirm_password:
            user.set_password(new_password)
            user.save()

            # Mark the password reset request as completed
            reset_request = PasswordResetRequest.objects.get(user=user)
            reset_request.delete()  # Remove the request since it is now completed

            # Automatically log the user in after password reset
            update_session_auth_hash(request, user)
            messages.success(request, "Password reset successful. You are now logged in.")
            return redirect('home')
        else:
            messages.error(request, "Passwords do not match.")
    
    return render(request, 'reset_password_in_login.html', {'user': user})
