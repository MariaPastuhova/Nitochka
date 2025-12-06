from django.shortcuts import render

def first(request):
    return render(request, 'main/first.html')

def scheme(request):
    return render(request, 'main/scheme.html')

def profile(request):
    return render(request, 'main/profile.html')
