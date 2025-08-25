from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Booking
from datetime import date, timedelta
from datetime import datetime, timedelta
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserProfile

def home(request):
    return render(request, 'home.html')

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import UserProfile

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        faculty = request.POST.get('faculty')
        department = request.POST.get('department')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        university_sports_club = request.POST.get('university_sports_club')

        
        if university_sports_club not in ['yes', 'no']:
            return render(request, 'signup.html', {'error': 'Please select Yes or No for University Sports Club.'})

        
        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists!'})

        
        if User.objects.filter(email=email).exists():
            return render(request, 'signup.html', {'error': 'Email already registered!'})

        
        if university_sports_club == 'no':
            if not faculty or not department:
                return render(request, 'signup.html', {
                    'error': 'Faculty and Department are required.'
                })
        else:
            
            faculty = ""
            department = ""

        
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        
        UserProfile.objects.create(
            user=user,
            faculty=faculty,
            department=department,
            phone=phone
        )

        return redirect('signin')

    return render(request, 'signup.html')

def signin(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        users = User.objects.filter(email=email)
        if not users.exists():
            return render(request, 'signin.html', {'error': 'Invalid email or password!'})

        
        user_obj = users.first()
        username = user_obj.username

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('main')
        else:
            return render(request, 'signin.html', {'error': 'Invalid email or password!'})

    return render(request, 'signin.html')


def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def main(request):
    return render(request, 'main.html')


TOURNAMENT_PRIORITY = {
    'University': 3,
    'Faculty': 2,
    'Department': 1,
}

@login_required
def booking(request):
    if request.method == 'POST':
        tournament = request.POST['tournament']
        number_of_days = int(request.POST['number_of_days'])
        total_matches = request.POST['total_matches']
        field = request.POST['field']
        sport = request.POST['sport']
        start_date = request.POST['date']

        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        new_priority = TOURNAMENT_PRIORITY.get(tournament, 0)

        
        for i in range(number_of_days):
            current_date = start_date + timedelta(days=i)
            existing = Booking.objects.filter(date=current_date, field=field).first()

            if existing:
                existing_priority = TOURNAMENT_PRIORITY.get(existing.tournament, 0)

                if new_priority <= existing_priority:
                    messages.error(
                        request, 
                        f"{field} is already booked on {current_date} by a higher or same priority tournament ({existing.tournament})."
                    )
                    return redirect('booking')  

        
        for i in range(number_of_days):
            current_date = start_date + timedelta(days=i)
            Booking.objects.filter(date=current_date, field=field).delete()

        
        for i in range(number_of_days):
            current_date = start_date + timedelta(days=i)
            Booking.objects.create(
                user=request.user,
                tournament=tournament,
                number_of_days=number_of_days,
                total_matches=total_matches,
                field=field,
                sport=sport,
                date=current_date
            )

        messages.success(request, "Booking successfully completed.")
        return redirect('main')

    return render(request, 'booking.html')

@login_required
def booking_history(request):
    today = date.today()
    next_week = today + timedelta(days=7)

    
    bookings = Booking.objects.filter(user=request.user, date__range=[today, next_week]).order_by('date')
    
    return render(request, 'booking_history.html', {'bookings': bookings})

from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Booking  

@login_required
def view_availability(request):
    today = date.today()
    next_week = today + timedelta(days=7)
    bookings = Booking.objects.filter(date__range=[today, next_week])

    fields = ['Tajuddin Hall field', 'Sheikh russel Hall field', 'Bangabandhu Hall field', 'Hstu School field']
    slots = []

    for single_date in (today + timedelta(n) for n in range(7)):
        for field in fields:
            booked_booking = bookings.filter(date=single_date, field=field).first()
            is_booked = booked_booking is not None

            booked_by = None
            sport = ''
            if is_booked:
                sport = booked_booking.sport
                try:
                    user_profile = booked_booking.user.userprofile

                    if user_profile.university_sports_club == 'yes':
                        booked_by = "University Sports Club"
                    elif user_profile.faculty:
                        booked_by = f"{user_profile.faculty} - {user_profile.department} Dept"
                    else:
                        booked_by = "University Sports Club"
                except Exception as e:
                    print(f"⚠️ Error for booking ID {booked_booking.id}: {e}")
                    booked_by = "UserProfile Missing"

            slots.append({
                'date': single_date,
                'field': field,
                'sport': sport,
                'is_booked': is_booked,
                'booked_by': booked_by,
            })

    return render(request, 'view_availability.html', {'bookings': slots})

from django.shortcuts import get_object_or_404

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    booking.delete()
    messages.success(request, "Booking cancelled successfully.")
    return redirect('booking_history')
