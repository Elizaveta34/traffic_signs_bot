from typing import List, Dict, Optional
from database import QuizDatabase # type: ignore
from .base_manager import BaseManager


class StatisticsManager(BaseManager):
    """
    Управление статистикой тестов пользователей.
    Наследуется от BaseManager.
    """

    def __init__(self, db: QuizDatabase):
        """Инициализация менеджера статистики."""
        super().__init__(db)

    def get_manager_name(self) -> str:
        """Получить название менеджера."""
        return "Менеджер статистики"

    def get_stats(self, user_id: int) -> Dict:
        """Получить статистику тестов пользователя."""
        if not self.validate_user_id(user_id):
            return {
                "total_sessions": 0,
                "total_questions": 0,
                "total_correct": 0,
                "best_score": 0,
                "worst_score": 0,
                "average_score": 0,
                "last_quiz_date": None,
                "categories_stats": [],
                "recent_sessions": []
            }

        cache_key = f"stats_{user_id}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached

        stats = self.db.get_user_statistics(user_id)
        self.set_cache(cache_key, stats, ttl=60)
        return stats
    # ==================== СОХРАНЕНИЕ РЕЗУЛЬТАТОВ ====================

    def save_quiz_result(self, user_id: int, category: str, total_questions: int,
                         correct_answers: int, duration_seconds: int) -> int:
        """Сохранить результат викторины."""
        try:
            result = self.db.save_quiz_session(user_id, category, total_questions,
                                                correct_answers, duration_seconds)
            if result > 0:
                self.clear_cache()  # Очищаем кэш после сохранения
            return result
        except Exception as e:
            print(self.handle_error(e, "сохранении результата"))
            return -1

    def save_answer_details(self, session_id: int, user_id: int, question_index: int,
                            question_text: str, user_answer: str, correct_answer: str,
                            is_correct: bool):
        """Сохранить детали ответа на вопрос."""
        try:
            self.db.save_quiz_answer(session_id, user_id, question_index, question_text,
                                      user_answer, correct_answer, is_correct)
        except Exception as e:
            print(self.handle_error(e, "сохранении ответа"))

    # ==================== ПОЛУЧЕНИЕ СТАТИСТИКИ ====================

    def get_total_sessions(self, user_id: int) -> int:
        """Получить количество пройденных тестов."""
        stats = self.get_stats(user_id)
        return stats['total_sessions']

    def get_total_questions_answered(self, user_id: int) -> int:
        """Получить общее количество отвеченных вопросов."""
        stats = self.get_stats(user_id)
        return stats['total_questions']

    def get_total_correct_answers(self, user_id: int) -> int:
        """Получить общее количество правильных ответов."""
        stats = self.get_stats(user_id)
        return stats['total_correct']

    def get_average_score(self, user_id: int) -> float:
        """Получить средний балл пользователя."""
        stats = self.get_stats(user_id)
        return stats['average_score']

    def get_best_score(self, user_id: int) -> int:
        """Получить лучший результат."""
        stats = self.get_stats(user_id)
        return stats['best_score']

    def get_worst_score(self, user_id: int) -> int:
        """Получить худший результат."""
        stats = self.get_stats(user_id)
        return stats['worst_score']

    def get_last_quiz_date(self, user_id: int) -> Optional[str]:
        """Получить дату последнего теста."""
        stats = self.get_stats(user_id)
        return stats['last_quiz_date']

    # ==================== СТАТИСТИКА ПО КАТЕГОРИЯМ ====================

    def get_category_statistics(self, user_id: int) -> List[Dict]:
        """Получить статистику по категориям."""
        stats = self.get_stats(user_id)
        return stats['categories_stats']

    def get_category_score(self, user_id: int, category: str) -> Dict:
        """Получить статистику по конкретной категории."""
        return self.db.get_category_stats(user_id, category)

    def get_best_category(self, user_id: int) -> Optional[Dict]:
        """Получить категорию с лучшим результатом."""
        categories = self.get_category_statistics(user_id)
        if not categories:
            return None
        return max(categories, key=lambda x: x['percentage'])

    def get_worst_category(self, user_id: int) -> Optional[Dict]:
        """Получить категорию с худшим результатом."""
        categories = self.get_category_statistics(user_id)
        if not categories:
            return None
        return min(categories, key=lambda x: x['percentage'])

    # ==================== ИСТОРИЯ ТЕСТОВ ====================

    def get_quiz_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Получить историю тестов пользователя."""
        limit = self.validate_limit(limit, 10, 50)
        return self.db.get_quiz_history(user_id, limit)

    def get_last_quiz(self, user_id: int) -> Optional[Dict]:
        """Получить последний тест пользователя."""
        history = self.get_quiz_history(user_id, 1)
        return history[0] if history else None

    def get_best_quiz(self, user_id: int) -> Optional[Dict]:
        """Получить лучший тест пользователя."""
        history = self.get_quiz_history(user_id, 100)
        if not history:
            return None
        return max(history, key=lambda x: x['percentage'])

    # ==================== ФОРМАТИРОВАНИЕ ====================

    def format_user_statistics(self, user_id: int, username: str = None) -> str:
        """Форматировать статистику пользователя для отправки."""
        stats = self.get_stats(user_id)

        name_text = f"для @{username}" if username else f"для пользователя {user_id}"

        text = f"📊 **Статистика {name_text}**\n\n"
        text += f"📝 **Общая статистика:**\n"
        text += f"• Всего тестов: {stats['total_sessions']}\n"
        text += f"• Всего вопросов: {stats['total_questions']}\n"
        text += f"• Правильных ответов: {stats['total_correct']}\n"

        if stats['total_questions'] > 0:
            text += f"• Средний балл: {stats['average_score']:.1f}%\n"
            text += f"• Лучший результат: {stats['best_score']} правильных\n"
            if stats['worst_score']:
                text += f"• Худший результат: {stats['worst_score']} правильных\n"

        if stats['last_quiz_date']:
            text += f"\n📅 Последний тест: {stats['last_quiz_date'][:16]}\n"

        if stats['categories_stats']:
            text += f"\n📂 **Статистика по категориям:**\n"
            for cat in stats['categories_stats']:
                text += f"• {cat['category']}: {cat['correct']}/{cat['total']} ({cat['percentage']}%)\n"

        if stats['recent_sessions']:
            text += f"\n🕐 **Последние 5 тестов:**\n"
            for session in stats['recent_sessions']:
                text += f"• {session['category']}: {session['correct']}/{session['total']} ({session['percentage']:.0f}%) - {session['duration']} сек.\n"

        return text

    def format_quiz_history(self, user_id: int, limit: int = 10) -> str:
        """Форматировать историю тестов пользователя."""
        history = self.get_quiz_history(user_id, limit)

        if not history:
            return "📜 **История тестов**\n\nУ вас пока нет пройденных тестов."

        text = "📜 **История тестов**\n\n"

        for i, session in enumerate(history, 1):
            status = "✅" if session['percentage'] >= 80 else "📚"
            text += f"{i}. {status} {session['category']}\n"
            text += f"   📊 {session['correct']}/{session['total']} ({session['percentage']:.0f}%)\n"
            text += f"   ⏱️ {session['duration']} сек.\n"
            text += f"   📅 {session['date'][:16]}\n\n"

        return text

    def format_short_statistics(self, user_id: int) -> str:
        """Форматировать краткую статистику пользователя."""
        stats = self.get_stats(user_id)

        text = f"📊 **Ваша статистика:**\n"
        text += f"• Тестов: {stats['total_sessions']}\n"
        text += f"• Вопросов: {stats['total_questions']}\n"
        text += f"• Правильно: {stats['total_correct']}\n"

        if stats['total_questions'] > 0:
            text += f"• Средний балл: {stats['average_score']:.1f}%"

        return text