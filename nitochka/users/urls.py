from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import RegisterUser
from .views import LoginUser

urlpatterns = [
    path('registration', RegisterUser.as_view(), name='registration'),
    path('login', LoginUser.as_view(), name='login'),
    path('logout', views.logout_user, name='logout'),
]