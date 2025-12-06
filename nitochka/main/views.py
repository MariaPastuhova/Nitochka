from django.shortcuts import render

from .scheme import get_context


def first(request):
    """Главная страница."""
    return render(request, "main/first.html")


def scheme(request):
    """Страница генератора схемы вышивки."""
    context = get_context(request)
    return render(request, "main/scheme.html", context)


def profile(request):
    """Страница пользовательского профиля."""
    return render(request, "main/profile.html")
