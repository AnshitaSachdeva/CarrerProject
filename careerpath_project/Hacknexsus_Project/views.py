from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import AppUser
from django.contrib.auth import get_user_model
User = get_user_model()
from django.contrib.auth.decorators import login_required
from datetime import datetime, timedelta
from django.contrib.auth import logout
from django.http import HttpResponseNotAllowed
import re
from django.db import IntegrityError

def index(request):
    return render(request, 'index.html')

def signup_view(request):
    """
    Handles user registration with a custom AppUser model.
    This view validates form data and uses the AppUserManager to create
    either a regular user or a superuser based on the 'role' field.
    """
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        role = request.POST.get('role')

        # 1. Password mismatch check
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'sign_up_page.html')

        # 2. Field validation
        if not re.fullmatch(r'\d{10}', phone):
            messages.error(request, "Phone number must be exactly 10 digits.")
            return render(request, 'sign_up_page.html')
        
        if not email or not name or not phone or not password or not gender or not address or not role:
            messages.error(request, "All fields are required.")
            return render(request, 'sign_up_page.html')

        try:
            # 3. Use the custom manager to create the user based on role
            if role == 'admin':
                # Call the create_superuser method if the role is 'admin'
                user = AppUser.objects.create_superuser(
                    email=email,
                    name=name,
                    phone=phone,
                    password=password,
                    gender=gender,
                    address=address
                )
            else:
                # Call the create_user method for regular users
                user = AppUser.objects.create_user(
                    email=email,
                    name=name,
                    phone=phone,
                    password=password,
                    gender=gender,
                    address=address
                )

            # 4. Show a success message and redirect to the login page
            messages.success(request, "Account created successfully. You can now log in.")
            
            # Redirect to the login page regardless of the user's role
            return redirect('loginPage')

        except IntegrityError:
            # This handles cases where email or phone already exist, as they are unique fields
            if AppUser.objects.filter(email=email).exists():
                messages.error(request, "Email already registered.")
            elif AppUser.objects.filter(phone=phone).exists():
                messages.error(request, "Phone number already registered.")
            return render(request, 'sign_up_page.html')

        except Exception as e:
            messages.error(request, f"An unexpected error occurred: {e}")
            return render(request, 'sign_up_page.html')

    return render(request, 'sign_up_page.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            
            # Redirect based on user role
            if user.is_superuser:
                messages.success(request, 'Logged in as Admin.')
                return redirect('admin_tasks')
            else:
                messages.success(request, 'Welcome back!')
                return redirect('dashboard_page')
        else:
            messages.error(request, 'Invalid email or password')
    return render(request, 'login_page.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('index')
    return HttpResponseNotAllowed(['POST'])


@login_required
def dashboard_page(request):
    user = request.user
    stats = {
        'tests_taken': 5,
        'average_score': 85,
        'last_test_date': datetime.now() - timedelta(days=7),
    }
    
    # Get all available skills from the database
    all_skills = Skill.objects.all()

    context = {
        'user': user,
        'stats': stats,
        # Pass the skills queryset to the template context
        'skills': all_skills,
    }
    return render(request, 'dashboard.html', context)


def contact_us(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        messages.success(request, 'Your message has been sent successfully!')
        return redirect('index')

    return render(request, 'contact_us.html')

def help_page(request):
    return render(request, 'help_page.html')


from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from skills.models import Skill

@login_required
def submit_skills(request):
    """
    Handles the submission of a user's skills from the dashboard form.
    It retrieves the selected skills and associates them with the logged-in user.
    """
    if request.method == 'POST':
        # Get the list of selected skill IDs from the form
        selected_skill_ids = request.POST.getlist('skills')

        # Get the currently logged-in user
        user = request.user

        # Fetch the Skill objects from the database based on the selected IDs
        skills_to_add = Skill.objects.filter(id__in=selected_skill_ids)

        # Update the user's skills.
        # .set() will replace all existing skills with the new list.
        # You can use .add() if you want to add to existing skills.
        user.user_skills.set(skills_to_add)
        request.session["jobs_source"] = "skills"
        messages.success(request, 'Your skills have been updated successfully!')
        return redirect('jobs_page')
    
    # If the request is not a POST, redirect to the dashboard to prevent direct access.
    messages.error(request, 'Invalid request method.')
    return redirect('dashboard_page')