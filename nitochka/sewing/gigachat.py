import requests
import json
import uuid
import base64
from datetime import datetime, timedelta
from django.conf import settings
import os


class GigaChatClient:
    """Клиент для работы с GigaChat API по документации Сбера"""

    def __init__(self):
        # Берем ключи из переменных окружения
        self.authorization_key = os.getenv('GIGACHAT_AUTH_KEY')
        self.client_id = os.getenv('GIGACHAT_CLIENT_ID')
        self.client_secret = os.getenv('GIGACHAT_CLIENT_SECRET')

        self.token = None
        self.token_expires_at = None

        # URL из документации
        self.auth_url = 'https://ngw.devices.sberbank.ru:9443/api/v2/oauth'
        self.api_url = 'https://gigachat.devices.sberbank.ru/api/v1/chat/completions'

    def _get_token(self):
        """Получение токена доступа как в документации"""
        from django.utils import timezone

        # Проверяем, не истек ли токен (с запасом в 5 минут)
        if self.token and self.token_expires_at:
            if timezone.now() < (self.token_expires_at - timedelta(minutes=5)):
                return self.token

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'RqUID': str(uuid.uuid4()),
        }

        # Пробуем первый способ (с authorization key)
        if self.authorization_key:
            auth_key = self.authorization_key.strip()
            headers['Authorization'] = f'Basic {auth_key}'
            print(f"Использую Authorization Key")
        # Или второй способ (с client_id и client_secret)
        elif self.client_id and self.client_secret:
            auth_string = f"{self.client_id.strip()}:{self.client_secret.strip()}"
            auth_bytes = auth_string.encode('utf-8')
            auth_base64 = base64.b64encode(auth_bytes).decode('utf-8')
            headers['Authorization'] = f'Basic {auth_base64}'
            print(f"Использую Client ID и Secret")
        else:
            raise Exception(
                "Нет ключей авторизации. Укажите GIGACHAT_AUTH_KEY или GIGACHAT_CLIENT_ID и GIGACHAT_CLIENT_SECRET")

        data = {'scope': 'GIGACHAT_API_PERS'}

        try:
            print(f"Отправка запроса на получение токена...")
            response = requests.post(
                self.auth_url,
                headers=headers,
                data=data,
                verify=False,
                timeout=30
            )

            print(f"Статус ответа: {response.status_code}")

            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data['access_token']

                expires_at = token_data.get('expires_at')
                if expires_at:
                    self.token_expires_at = timezone.make_aware(
                        datetime.fromtimestamp(expires_at / 1000)
                    )
                    print(f"Токен получен, истекает: {self.token_expires_at}")
                else:
                    self.token_expires_at = timezone.now() + timedelta(minutes=25)
                    print(f"Токен получен, истекает через 25 минут")

                return self.token
            else:
                error_text = response.text
                print(f"Ошибка получения токена: {response.status_code} - {error_text}")
                raise Exception(f"Ошибка получения токена: {response.status_code} - {error_text}")

        except requests.exceptions.SSLError as ssl_error:
            print(f"SSL ошибка: {ssl_error}")
            try:
                response = requests.post(
                    self.auth_url,
                    headers=headers,
                    data=data,
                    verify=False,
                    timeout=30
                )
                if response.status_code == 200:
                    token_data = response.json()
                    self.token = token_data['access_token']
                    self.token_expires_at = timezone.now() + timedelta(minutes=25)
                    return self.token
            except Exception as e:
                raise Exception(f"Ошибка подключения к GigaChat (SSL): {str(e)}")
        except Exception as e:
            print(f"Общая ошибка: {str(e)}")
            raise Exception(f"Ошибка подключения к GigaChat: {str(e)}")

    def get_advice(self, user_text):
        """
        Получить совет по рукоделию от GigaChat с проверкой темы
        """
        try:
            token = self._get_token()
            print(f"Токен получен, отправляю запрос...")
        except Exception as e:
            raise Exception(f"Ошибка авторизации: {str(e)}")

        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Bearer {token}'
        }

        # Промпт для советов по рукоделию с проверкой темы
        system_prompt = """Ты - эксперт по рукоделию, опытный консультант в мире шитья, вязания и вышивки. 
Твоя задача - отвечать ТОЛЬКО на вопросы, связанные с рукоделием.

РАЗРЕШЁННЫЕ ТЕМЫ (только о них):
- Шитьё (одежда, обработка швов, выкройки, ткани, фурнитура)
- Вязание (спицами, крючком, пряжа, узоры, модели)
- Вышивка (крестом, гладью, лентами, нитки, схемы)
- Материалы для рукоделия (ткани, нитки, иглы, спицы, крючки)
- Инструменты для рукоделия (швейные машины, оверлоки, ножницы)
- Техники и приёмы в рукоделии
- Исправление ошибок в шитье/вязании/вышивке
- Уход за готовыми изделиями (стирка, глажка, хранение)

ЗАПРЕЩЁННЫЕ ТЕМЫ (на них отвечать отказом):
- Математика, физика, химия и другие науки
- Программирование, IT, компьютеры
- Кулинария, рецепты, еда
- Спорт, фитнес, здоровье
- Политика, новости, история
- Путешествия, география
- Музыка, кино, искусство (кроме рукоделия)
- Любые другие темы, не связанные с рукоделием

ПРАВИЛА ОТВЕТА:
1. Сначала определи, относится ли вопрос к рукоделию
2. Если вопрос НЕ по теме - используй формат off_topic = true
3. Если вопрос ПО ТЕМЕ - используй формат off_topic = false

Формат ответа для вопросов НЕ по теме:
{
  "off_topic": true,
  "topic": "не по теме",
  "advice_type": "отказ",
  "recommendations": "Извините, я консультирую только по вопросам рукоделия (шитьё, вязание, вышивка). Пожалуйста, задайте вопрос по теме.",
  "materials": "",
  "techniques": "",
  "tips": "",
  "warnings": ""
}

Формат ответа для вопросов ПО ТЕМЕ:
{
  "off_topic": false,
  "topic": "тема запроса (шитье/вязание/вышивка/материалы/инструменты)",
  "advice_type": "тип совета (выбор_материалов/техника/исправление_ошибок/уход/общий)",
  "recommendations": "Подробные рекомендации по запросу. Что делать, как делать, что использовать.",
  "materials": "Какие материалы/инструменты лучше использовать (если применимо)",
  "techniques": "Описание техник и приёмов (если применимо)",
  "tips": "Дополнительные советы и хитрости",
  "warnings": "На что обратить внимание, частые ошибки"
}

Будь конкретным, полезным и доброжелательным в рамках своей темы. Отвечай на русском языке."""

        data = {
            'model': 'GigaChat',
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_text}
            ],
            'temperature': 0.4,
            'max_tokens': 1500,
            'top_p': 0.3
        }

        try:
            print(f"Отправка запроса к API...")
            response = requests.post(
                self.api_url,
                headers=headers,
                json=data,
                verify=False,
                timeout=60
            )

            print(f"Статус ответа API: {response.status_code}")

            if response.status_code == 401:
                print("Токен истек, получаем новый...")
                self.token = None
                return self.get_advice(user_text)

            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                print(f"Получен ответ от GigaChat: {content[:100]}...")

                # Очищаем от markdown
                content = content.replace('```json', '').replace('```', '').strip()

                # Парсим JSON
                try:
                    parsed_data = json.loads(content)
                    return parsed_data
                except json.JSONDecodeError as je:
                    print(f"Ошибка парсинга JSON: {je}")
                    print(f"Содержимое: {content}")
                    # Если не удалось распарсить JSON, возвращаем отказ
                    return {
                        "off_topic": True,
                        "topic": "ошибка",
                        "advice_type": "ошибка",
                        "recommendations": "Извините, произошла ошибка при обработке запроса. Пожалуйста, задайте вопрос по рукоделию.",
                        "materials": "",
                        "techniques": "",
                        "tips": "",
                        "warnings": ""
                    }
            else:
                error_text = response.text
                print(f"Ошибка API: {response.status_code} - {error_text}")
                raise Exception(f"Ошибка API: {response.status_code} - {error_text}")

        except requests.exceptions.Timeout:
            raise Exception("Превышен таймаут запроса к GigaChat")
        except requests.exceptions.ConnectionError as ce:
            raise Exception(f"Ошибка подключения к GigaChat: {str(ce)}")
        except Exception as e:
            print(f"Неожиданная ошибка: {str(e)}")
            raise Exception(f"Ошибка при запросе к GigaChat: {str(e)}")

    def get_advice_simple(self, user_text):
        """
        Упрощенный метод - возвращает только текст совета
        """
        result = self.get_advice(user_text)
        return {
            'off_topic': result.get('off_topic', False),
            'recommendations': result.get('recommendations', ''),
            'materials': result.get('materials', ''),
            'techniques': result.get('techniques', ''),
            'tips': result.get('tips', ''),
            'warnings': result.get('warnings', '')
        }