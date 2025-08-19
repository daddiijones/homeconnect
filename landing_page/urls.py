from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Assign the home view to the root URL
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    ]
