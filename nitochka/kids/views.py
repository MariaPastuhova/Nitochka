from django.shortcuts import render


def first_kids(request):
    return render(request, "kids/first_kids.html")

def draw(request):
    return render(request, "kids/draw.html")

def bear(request):
    return render(request, "kids/bear.html")

def bunny(request):
    return render(request, "kids/bunny.html")

def car(request):
    return render(request, "kids/car.html")

def flower(request):
    return render(request, "kids/flower.html")
