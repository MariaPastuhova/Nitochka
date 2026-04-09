from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import MeasurementSet, Pattern
from .forms import MeasurementForm, PatternSelectForm
from .utils.skirt import SkirtBuilder
from .utils.tshirt import TshirtBuilder
from .utils.export import export_svg_to_pdf, export_svg_direct


@login_required
def measurements_list(request):
    """Список наборов мерок пользователя"""
    measurements = MeasurementSet.objects.filter(user=request.user)
    return render(request, 'dressmaking/measurements_list.html', {'measurements': measurements})


@login_required
def create_measurements(request):
    """Создание нового набора мерок"""
    if request.method == 'POST':
        form = MeasurementForm(request.POST)
        if form.is_valid():
            measurement = form.save(commit=False)
            measurement.user = request.user
            measurement.save()
            messages.success(request, 'Мерки успешно сохранены!')
            return redirect('dressmaking:select_pattern', measurement_id=measurement.id)
    else:
        form = MeasurementForm()

    return render(request, 'dressmaking/create_measurements.html', {'form': form})


@login_required
def select_pattern(request, measurement_id):
    """Выбор типа выкройки"""
    measurement = get_object_or_404(MeasurementSet, id=measurement_id, user=request.user)

    if request.method == 'POST':
        form = PatternSelectForm(request.POST)
        if form.is_valid():
            pattern_type = form.cleaned_data['pattern_type']
            return redirect('dressmaking:generate_pattern', measurement_id=measurement.id, pattern_type=pattern_type)
    else:
        form = PatternSelectForm()

    return render(request, 'dressmaking/select_pattern.html', {
        'form': form,
        'measurement': measurement
    })


@login_required
def generate_pattern(request, measurement_id, pattern_type):
    """Генерация выкройки"""
    measurement = get_object_or_404(MeasurementSet, id=measurement_id, user=request.user)
    measurements_dict = measurement.get_measurements_dict()

    if pattern_type == 'skirt':
        builder = SkirtBuilder(measurements_dict)
        svg_data = builder.to_svg()
        pattern_name = f"Прямая юбка ({measurement.name})"
    elif pattern_type == 'tshirt':
        builder = TshirtBuilder(measurements_dict)
        svg_data = builder.to_svg()
        pattern_name = f"Футболка ({measurement.name})"
    else:
        messages.error(request, 'Неверный тип выкройки')
        return redirect('dressmaking:select_pattern', measurement_id=measurement.id)

    # Сохраняем выкройку в БД
    pattern = Pattern.objects.create(
        user=request.user,
        measurement_set=measurement,
        pattern_type=pattern_type,
        name=pattern_name,
        svg_data=svg_data
    )

    return render(request, 'dressmaking/pattern_detail.html', {
        'pattern': pattern,
        'svg_data': svg_data
    })


@login_required
def export_pattern(request, pattern_id, format):
    """Экспорт выкройки в SVG или PDF"""
    pattern = get_object_or_404(Pattern, id=pattern_id, user=request.user)

    if format == 'svg':
        return export_svg_direct(pattern.svg_data, f"{pattern.name}.svg")
    elif format == 'pdf':
        return export_svg_to_pdf(pattern.svg_data, f"{pattern.name}.pdf")
    else:
        messages.error(request, 'Неверный формат экспорта')
        return redirect('dressmaking:pattern_detail', pattern_id=pattern.id)


@login_required
def pattern_detail(request, pattern_id):
    """Детальный просмотр выкройки"""
    pattern = get_object_or_404(Pattern, id=pattern_id, user=request.user)
    return render(request, 'dressmaking/pattern_detail.html', {
        'pattern': pattern,
        'svg_data': pattern.svg_data
    })


@login_required
def pattern_list(request):
    """Список сохранённых выкроек"""
    patterns = Pattern.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'dressmaking/pattern_list.html', {'patterns': patterns})