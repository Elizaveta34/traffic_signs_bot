
"""
Модуль models содержит все бизнес-классы для работы с данными бота.

Классы:
    - BaseManager: Базовый класс для всех менеджеров
    - SignCategory: Вся информация о дорожных знаках и категориях
    - ProgressManager: Управление прогрессом изучения по категориям
    - SearchEngine: Поиск знаков по ключевым словам
    - QuizManager: Управление викториной (тестом по знакам)
    - StatisticsManager: Управление статистикой тестов
    - UserManager: Управление пользователями (регистрация, профиль)
    - FeedbackManager: Управление обратной связью от пользователей
"""

from .base_manager import BaseManager
from .sign_category import SignCategory
from .progress_manager import ProgressManager
from .search_engine import SearchEngine
from .quiz_manager import QuizManager
from .statistics_manager import StatisticsManager
from .user_manager import UserManager
from .feedback_manager import FeedbackManager

__all__ = [
    'BaseManager',
    'SignCategory',
    'ProgressManager',
    'SearchEngine',
    'QuizManager',
    'StatisticsManager',
    'UserManager',
    'FeedbackManager'
]