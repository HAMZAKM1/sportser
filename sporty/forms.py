from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Match, Ground, Message

# -------------------------------
# USER REGISTRATION FORM
# -------------------------------
class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows':3}), required=False)
    location = forms.CharField(max_length=100, required=False)
    profile_image = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'bio', 'location', 'profile_image']


# -------------------------------
# PROFILE EDIT FORM
# -------------------------------
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'bio', 'location', 'profile_image']


# -------------------------------
# MATCH FORM
# -------------------------------
class MatchForm(forms.ModelForm):
    date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )
    class Meta:
        model = Match
        fields = ['sport', 'location', 'date', 'capacity']


# -------------------------------
# GROUND FORM (Optional)
# -------------------------------
class GroundForm(forms.ModelForm):
    class Meta:
        model = Ground
        fields = ['name', 'location', 'price_per_hour', 'image']


# -------------------------------
# CHAT MESSAGE FORM
# -------------------------------
class MessageForm(forms.ModelForm):
    text = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Type a message...', 'class':'form-control'})
    )
    class Meta:
        model = Message
        fields = ['text']
