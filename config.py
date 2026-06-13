from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class BotConfig:
    """Конфигурация бота"""

    # ==================== ОСНОВНЫЕ НАСТРОЙКИ ====================
    token: str = "7956671429:AAFmwtpxRaQojuvgfo4WSgoakFN2b66I90Q"
    debug: bool = True
    skip_updates: bool = True

    # ==================== НАСТРОЙКИ ПРОКСИ ====================
    # ВКЛЮЧАЕМ ПРОКСИ (через Throne)
    use_proxy: bool = True
    proxy_type: str = "SOCKS5"
    proxy_host: str = "127.0.0.1"
    proxy_port: int = 2080
    proxy_secret: str = ""
    proxy_login: str = ""
    proxy_password: str = ""

    # ==================== ПУТИ К ДАННЫМ ====================
    db_path: str = "progress.db"
    images_base_path: str = "C:/Users/INFINIX/OneDrive/Desktop/ооп/"

    # ==================== СООБЩЕНИЯ БОТА ====================
    messages: Dict[str, str] = None

    # ==================== НАСТРОЙКИ ВИКТОРИНЫ ====================
    quiz_questions_count: int = 10
    excellent_percent: int = 80
    good_percent: int = 60
    average_percent: int = 40

    # ==================== НАСТРОЙКИ EMAIL (Mail.ru) ====================
    email_enabled: bool = True

    # SMTP настройки для Mail.ru
    email_smtp_host: str = "smtp.mail.ru"
    email_smtp_port: int = 465

    # Данные для авторизации
    email_username: str = "elizavetsrrr@mail.ru"      # ЗАМЕНИТЕ на ваш email
    email_password: str = "JAVizvWBxO7gWRE60B6P" # ВСТАВЬТЕ сюда пароль из шага 6

    # Кому отправлять (можно тот же адрес)
    email_recipient: str = "elizavetsrrr@mail.ru"     # ЗАМЕНИТЕ на ваш email

    # Шифрование
    email_use_tls: bool = False   # Для порта 465 не используем TLS
    email_use_ssl: bool = True    # Используем SSL

    # ==================== НАСТРОЙКИ АВТОМАТИЧЕСКОЙ СТАТИСТИКИ ====================
    auto_stats_enabled: bool = True
    stats_send_time: str = "09:00"  # Время отправки статистики (в 9 утра)

    # ==================== НАСТРОЙКИ АДМИНИСТРАТОРА ====================
    admin_id: int = 772969063  # ВАШ TELEGRAM ID (можно узнать через /myid)

    def __post_init__(self):
        self.messages = {
            "start": "🚦 Привет! Я помогу тебе выучить дорожные знаки ПДД!",
            "help": "📖 Доступные команды:\n/start - начать\n/search - поиск знака\n/progress - мой прогресс\n/quiz - тест по знакам\n/stats - статистика\n/feedback - обратная связь",
            "error": "❌ Произошла ошибка. Попробуйте позже.",
            "no_results": "❌ Знаки не найдены.",
            "search_prompt": "🔍 Введите название знака:",
            "progress_header": "📊 **Ваш прогресс изучения**",
            "categories_total": "📈 Всего категорий:",
            "categories_completed": "✅ Изучено категорий:",
            "progress_percent": "📊 Прогресс:",
            "studied_categories": "**Изученные категории:**",
            "quiz_start": "📝 **Тест по дорожным знакам**",
            "quiz_rules": "Вам будет показано 10 случайных знаков.\nНужно выбрать правильное название знака.",
            "quiz_question": "❓ **Как называется этот дорожный знак?**",
            "quiz_correct": "✅ Правильно!",
            "quiz_wrong": "❌ Неправильно!",
            "quiz_results": "📊 **Результаты теста**",
            "quiz_time": "⏱️ Время:",
            "excellent": "🏆 **Отлично!** Вы хорошо знаете знаки!",
            "good": "👍 **Хорошо!** Но есть куда расти.",
            "average": "📚 **Неплохо!** Повторите знаки еще раз.",
            "poor": "📖 **Нужно повторить!** Изучите знаки в разделе 'Изучать знаки'.",
            "feedback_prompt": "📝 **Как оставить отзыв или сообщить об ошибке?**\n\nПросто напишите после команды /feedback ваше сообщение.",
            "feedback_thanks": "✅ **Спасибо за обратную связь!**\n\nВаше сообщение отправлено разработчику.",
            "bot_info": "ℹ️ **О боте**\n\nБот помогает изучать дорожные знаки ПДД:\n• 📚 8 категорий знаков\n• 🖼️ Изображения каждого знака\n• 🔍 Поиск по названию\n• 📊 Отслеживание прогресса\n• 📝 Тест по знакам\n• 📈 Статистика тестов\n• 📝 Обратная связь (/feedback)",
        }

    @property
    def proxy_url(self) -> Optional[str]:
        if not self.use_proxy:
            return None
        return f"socks5://{self.proxy_host}:{self.proxy_port}"