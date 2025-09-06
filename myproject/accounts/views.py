from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserUpdateForm, ProfileUpdateForm, CourseForm
from .models import Profile, Course

def home(request):
    return render(request, 'accounts/home.html')

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('confirm')

        if not username or not email or not password or not password2:
            messages.error(request, 'Veuillez remplir tous les champs.')
            return redirect('register')

        if password == password2:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Nom d’utilisateur déjà utilisé.')
                return redirect('register')
            elif User.objects.filter(email=email).exists():
                messages.error(request, 'Email déjà utilisé.')
                return redirect('register')
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
                user.save()
                messages.success(request, 'Compte créé avec succès.')
                return redirect('login')
        else:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return redirect('register')
    else:
        return render(request, 'accounts/register.html')

def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if not username or not password:
            messages.error(request, 'Veuillez remplir tous les champs.')
            return redirect('login')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenue {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Nom d’utilisateur ou mot de passe invalide.')
            return redirect('login')
    return render(request, 'accounts/login.html')

def logout_user(request):
    logout(request)
    messages.success(request, 'Déconnexion réussie.')
    return redirect('login')

@login_required
def dashboard(request):
    domains = request.user.profile.domains.all()
    # latest_news يمكن تضيفه لاحقاً
    context = {
        'domains': domains,
        'latest_news': [],  # مؤقت
        'courses': Course.objects.all(),  # إذا كنت تريد عرض الدورات أيضاً
    }
    return render(request, 'accounts/dashboard.html', context)

@login_required
def profile(request):
    # التأكد من وجود Profile
    if not hasattr(request.user, 'profile'):
        Profile.objects.create(user=request.user)

    u_form = UserUpdateForm(instance=request.user)
    p_form = ProfileUpdateForm(instance=request.user.profile)
    c_form = CourseForm()

    if request.method == 'POST':
        if 'update_profile' in request.POST:
            u_form = UserUpdateForm(request.POST, instance=request.user)
            p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
            if u_form.is_valid() and p_form.is_valid():
                u_form.save()
                p_form.save()
                messages.success(request, 'Votre profil a été mis à jour!')
                return redirect('profile')
        elif 'add_course' in request.POST:
            c_form = CourseForm(request.POST, request.FILES)
            if c_form.is_valid():
                course = c_form.save(commit=False)
                course.user = request.user
                course.save()
                messages.success(request, 'Cours ajouté avec succès!')
                return redirect('profile')

    courses = Course.objects.filter(user=request.user)

    context = {
        'u_form': u_form,
        'p_form': p_form,
        'c_form': c_form,
        'courses': courses,
    }
    return render(request, 'accounts/profile.html', context)