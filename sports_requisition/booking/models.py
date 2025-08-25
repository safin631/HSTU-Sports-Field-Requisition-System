from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    university_sports_club = models.CharField(
    max_length=3,
    choices=[('yes', 'Yes'), ('no', 'No')],
    default='no'
)
    faculty = models.CharField(max_length=100, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=15)
    



    def __str__(self):
        return self.user.username

class Booking(models.Model):
    TOURNAMENT_CHOICES = [
        ('University', 'University Tournament'),
        ('Faculty', 'Faculty Tournament'),
        ('Department', 'Department Tournament'),
    ]
    SPORTS_CHOICES = [
        ('Cricket', 'Cricket'),
        ('Football', 'Football'),
    ]
    FIELD_CHOICES = [
        ('Tajuddin Hall field', 'Tajuddin Hall field'),
        ('Sheikh russel Hall field', 'Sheikh russel Hall field'),
        ('Bangabandhu Hall field', 'Bangabandhu Hall field'),
        ('Hstu School field', 'Hstu School field'),
    ]
    


    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tournament = models.CharField(max_length=20, choices=TOURNAMENT_CHOICES)
    number_of_days = models.IntegerField()
    total_matches = models.IntegerField()
    field = models.CharField(max_length=30, choices=FIELD_CHOICES)
    sport = models.CharField(max_length=10, choices=SPORTS_CHOICES)
    date = models.DateField()

    def __str__(self):
        return f"{self.tournament} on {self.date} ({self.field})"
