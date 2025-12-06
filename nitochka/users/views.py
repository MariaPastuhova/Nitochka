from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from .forms import RegisterUserForm
from .forms import LoginUserForm
from django.shortcuts import render
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.contrib.auth import logout

def login(request):
    return render(request, 'users/login.html')


class RegisterUser(CreateView):
    form_class = RegisterUserForm
    template_name = 'users/registration.html'
    success_url = reverse_lazy('login')

    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Регистрация"
        return context

class LoginUser(LoginView):
    form_class = LoginUserForm
    template_name = 'users/login.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Авторизация"
        return context
    def get_success_url(self):
        return reverse_lazy('first')

def logout_user(request):
    logout(request)
    return redirect('first')