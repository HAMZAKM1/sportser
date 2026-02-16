# sporty/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import User, BuddyRequest, Match, Ground, Message
from .forms import UserRegisterForm, UserProfileForm, MatchForm, GroundForm, MessageForm

# ==============================
# AUTHENTICATION VIEWS
# ==============================

def register_view(request):
    sports_list = [
        "Football", "Cricket", "Badminton", "Tennis", "Basketball", "Running"
    ]

    if request.method == "POST":
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Account created successfully! Please log in.")
            return redirect("login")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserRegisterForm()

    return render(request, "sporty/register.html", {
        "form": form,
        "sports_list": sports_list,
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    error = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("dashboard")
        else:
            error = "Invalid username or password."

    return render(request, "sporty/login.html", {"error": error})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')


# ==============================
# DASHBOARD VIEW
# ==============================

@login_required
def dashboard(request):
    # Make sure your Match model's 'players' field has related_name='matches'
    try:
        matches = request.user.matches.all()
    except AttributeError:
        # fallback if no related_name
        matches = Match.objects.filter(players=request.user)

    buddies = BuddyRequest.objects.filter(receiver=request.user, status='accepted')
    upcoming_matches = matches.filter(date__gte=timezone.now()).order_by('date')

    context = {
        'matches': matches,
        'buddies': buddies,
        'upcoming_matches': upcoming_matches,
    }
    return render(request, 'dashboard.html', context)


# ==============================
# PROFILE VIEWS
# ==============================

@login_required
def profile(request):
    return render(request, 'profile/profile.html', {'user': request.user})


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'profile/edit_profile.html', {'form': form})


# ==============================
# BUDDY SYSTEM
# ==============================

@login_required
def send_buddy_request(request, user_id):
    receiver = get_object_or_404(User, id=user_id)
    BuddyRequest.objects.get_or_create(sender=request.user, receiver=receiver, status='pending')
    messages.success(request, f"Buddy request sent to {receiver.username}")
    return redirect('dashboard')


@login_required
def accept_buddy_request(request, request_id):
    buddy_request = get_object_or_404(BuddyRequest, id=request_id, receiver=request.user)
    buddy_request.status = 'accepted'
    buddy_request.save()
    messages.success(request, f"You are now buddies with {buddy_request.sender.username}")
    return redirect('dashboard')


@login_required
def reject_buddy_request(request, request_id):
    buddy_request = get_object_or_404(BuddyRequest, id=request_id, receiver=request.user)
    buddy_request.status = 'rejected'
    buddy_request.save()
    messages.info(request, f"Buddy request from {buddy_request.sender.username} rejected")
    return redirect('dashboard')


# ==============================
# MATCH VIEWS
# ==============================

@login_required
def match_list(request):
    matches = Match.objects.all().order_by('date')
    return render(request, 'matches/match_list.html', {'matches': matches})


@login_required
def match_detail(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    return render(request, 'matches/match_detail.html', {'match': match})


@login_required
def create_match(request):
    if request.method == 'POST':
        form = MatchForm(request.POST)
        if form.is_valid():
            match = form.save(commit=False)
            match.host = request.user
            match.save()
            match.players.add(request.user)
            messages.success(request, "Match created successfully!")
            return redirect('match_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = MatchForm()
    return render(request, 'matches/create_match.html', {'form': form})


@login_required
def join_match(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    if match.players.count() < match.capacity:
        match.players.add(request.user)
        messages.success(request, f"You joined {match.sport} match!")
    else:
        messages.error(request, "Match is full.")
    return redirect('match_list')


@login_required
def leave_match(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    match.players.remove(request.user)
    messages.info(request, f"You left {match.sport} match")
    return redirect('match_list')


# ==============================
# GROUND VIEWS
# ==============================

@login_required
def ground_list(request):
    grounds = Ground.objects.all()
    return render(request, 'grounds/ground_list.html', {'grounds': grounds})


@login_required
def ground_detail(request, ground_id):
    ground = get_object_or_404(Ground, id=ground_id)
    return render(request, 'grounds/ground_detail.html', {'ground': ground})


@login_required
def book_ground(request, ground_id):
    ground = get_object_or_404(Ground, id=ground_id)
    # Example simple booking logic
    messages.success(request, f"You booked {ground.name} successfully!")
    return redirect('ground_list')


# ==============================
# CHAT VIEWS
# ==============================

@login_required
def chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    messages_list = Message.objects.filter(
        sender__in=[request.user, other_user],
        receiver__in=[request.user, other_user]
    ).order_by('timestamp')

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.receiver = other_user
            message.save()
            return redirect('chat', user_id=other_user.id)
    else:
        form = MessageForm()

    context = {
        'other_user': other_user,
        'messages_list': messages_list,
        'form': form
    }
    return render(request, 'chat/chat.html', context)
@login_required
def buddies_list(request):
    buddies = BuddyRequest.objects.filter(
        receiver=request.user, status='accepted'
    )
    return render(request, 'buddies/buddies_list.html', {'buddies': buddies})
@login_required
def remove_buddy(request, buddy_id):
    buddy = get_object_or_404(BuddyRequest, id=buddy_id, receiver=request.user, status='accepted')
    buddy.delete()
    messages.success(request, f"{buddy.sender.username} has been removed from your buddies.")
    return redirect('buddies_list')
