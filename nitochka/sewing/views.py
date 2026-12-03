from django.shortcuts import render
from django.contrib import messages
from django.http import JsonResponse
from .models import Advice
from .gigachat import GigaChatClient
import json

gigachat = GigaChatClient()


def index(request):
    """
    Одна страница для советов по рукоделию
    """

    context = {}

    if request.method == 'POST':
        user_query = request.POST.get('query', '').strip()

        if user_query:
            try:
                result = gigachat.get_advice(user_query)

                # Сохраняем в базу данных
                advice = Advice.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    user_query=user_query,
                    topic=result.get('topic', ''),
                    advice_type=result.get('advice_type', ''),
                    recommendations=result.get('recommendations', ''),
                    materials=result.get('materials', ''),
                    techniques=result.get('techniques', ''),
                    tips=result.get('tips', ''),
                    warnings=result.get('warnings', ''),
                    off_topic=result.get('off_topic', False),
                    raw_response=result
                )

                context['advice'] = {
                    'off_topic': advice.off_topic,
                    'topic': advice.topic,
                    'advice_type': advice.advice_type,
                    'recommendations': advice.recommendations,
                    'materials': advice.materials,
                    'techniques': advice.techniques,
                    'tips': advice.tips,
                    'warnings': advice.warnings,
                    'created_at': advice.created_at
                }
                context['success'] = True

            except Exception as e:
                messages.error(request, f'Ошибка: {str(e)}')
        else:
            messages.warning(request, 'Введите запрос')

    context['recent_advice'] = Advice.objects.all()[:5]

    return render(request, 'sewing/index.html', context)


def api_get_advice(request):
    """
    AJAX endpoint для получения совета без перезагрузки страницы
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_query = data.get('query', '')

            result = gigachat.get_advice(user_query)

            advice = Advice.objects.create(
                user=request.user if request.user.is_authenticated else None,
                user_query=user_query,
                topic=result.get('topic', ''),
                advice_type=result.get('advice_type', ''),
                recommendations=result.get('recommendations', ''),
                materials=result.get('materials', ''),
                techniques=result.get('techniques', ''),
                tips=result.get('tips', ''),
                warnings=result.get('warnings', ''),
                off_topic=result.get('off_topic', False),
                raw_response=result
            )

            return JsonResponse({
                'success': True,
                'advice': {
                    'id': advice.id,
                    'off_topic': advice.off_topic,
                    'topic': advice.topic,
                    'advice_type': advice.advice_type,
                    'recommendations': advice.recommendations,
                    'materials': advice.materials,
                    'techniques': advice.techniques,
                    'tips': advice.tips,
                    'warnings': advice.warnings,
                    'created_at': advice.created_at.strftime('%d.%m.%Y %H:%M')
                }
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)