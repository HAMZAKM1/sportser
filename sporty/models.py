from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# ============================
# CUSTOM USER MODEL
# ============================
class User(AbstractUser):
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    profile_image = models.ImageField(upload_to="profiles/", blank=True, null=True)

    # Sports interests (from register.html checkboxes)
    sports = models.JSONField(default=list, blank=True)

    # Avoid conflicts with default auth relations
    groups = models.ManyToManyField(
        "auth.Group",
        related_name="sportser_users",
        blank=True,
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="sportser_users",
        blank=True,
    )

    def __str__(self):
        return self.username


# ============================
# BUDDY SYSTEM
# ============================
class BuddyRequest(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    )

    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="sent_buddy_requests"
    )
    receiver = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="received_buddy_requests"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("sender", "receiver")

    def __str__(self):
        return f"{self.sender} → {self.receiver} ({self.status})"


# ============================
# MATCHES
# ============================
class Match(models.Model):
    sport = models.CharField(max_length=50)
    host = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="hosted_matches"
    )
    players = models.ManyToManyField(
        User, related_name="joined_matches", blank=True
    )
    location = models.CharField(max_length=100)
    date = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sport} @ {self.location}"


# ============================
# GROUNDS
# ============================
class Ground(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    price_per_hour = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="grounds/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ============================
# CHAT / MESSAGES
# ============================
class Message(models.Model):
    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="sent_messages"
    )
    receiver = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="received_messages"
    )
    text = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ["timestamp"]

    def __str__(self):
        return f"{self.sender} → {self.receiver}: {self.text[:25]}"
