from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('signin/', views.signin, name='signin'),
    path('logout/', views.logout_view, name='logout'),
    path('main/', views.main, name='main'),
    path('booking/', views.booking, name='booking'),
    path('booking_history/', views.booking_history, name='booking_history'),
    path('view_availability/', views.view_availability, name='view_availability'),
    path('cancel_booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),

]
