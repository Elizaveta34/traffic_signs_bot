from typing import List, Set, Dict, Optional
from database import QuizDatabase # type: ignore
from .base_manager import BaseManager


class ProgressManager(BaseManager):
    """
    Управление прогрессом изучения пользователя по категориям и знакам.
    Наследуется от BaseManager.
    """

    def __init__(self, db: QuizDatabase):
        """Инициализация менеджера прогресса."""
        super().__init__(db)

    def get_manager_name(self) -> str:
        """Получить название менеджера."""
        return "Менеджер прогресса"

    def get_stats(self, user_id: int) -> Dict:
        """Получить статистику прогресса пользователя."""
        if not self.validate_user_id(user_id):
            return {"signs_viewed": 0, "total_views": 0}

        cache_key = f"progress_stats_{user_id}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached

        stats = self.db.get_signs_stats(user_id)
        self.set_cache(cache_key, stats, ttl=30)
        return stats

    # ==================== КАТЕГОРИИ ====================

    def mark_category_visited(self, user_id: int, category_key: str) -> bool:
        """Отметить, что пользователь посетил категорию."""
        try:
            result = self.db.mark_category_visited(user_id, category_key)
            if result:
                self.clear_cache()
            return result
        except Exception as e:
            print(self.handle_error(e, "отметке категории"))
            return False

    def get_visited_categories(self, user_id: int) -> Set[str]:
        """Получить список категорий, которые посетил пользователь."""
        return self.db.get_visited_categories(user_id)

    def is_category_visited(self, user_id: int, category_key: str) -> bool:
        """Проверить, посетил ли пользователь категорию."""
        visited = self.get_visited_categories(user_id)
        return category_key in visited

    def get_completed_categories_count(self, user_id: int) -> int:
        """Получить количество завершённых (посещённых) категорий."""
        return len(self.get_visited_categories(user_id))

    def get_completion_percentage(self, user_id: int, total_categories: int) -> float:
        """Рассчитать процент прогресса по категориям."""
        visited = self.get_completed_categories_count(user_id)
        if total_categories == 0:
            return 0.0
        return round((visited / total_categories) * 100, 2)

    # ==================== ЗНАКИ ====================

    def mark_sign_viewed(self, user_id: int, sign_name: str) -> bool:
        """Отметить, что пользователь просмотрел знак."""
        try:
            return self.db.mark_sign_viewed(user_id, sign_name)
        except Exception as e:
            print(self.handle_error(e, "отметке просмотра знака"))
            return False

    def get_viewed_signs_count(self, user_id: int) -> int:
        """Получить количество просмотренных знаков."""
        stats = self.get_stats(user_id)
        return stats['signs_viewed']

    def get_total_views_count(self, user_id: int) -> int:
        """Получить общее количество просмотров знаков (с учётом повторных)."""
        stats = self.get_stats(user_id)
        return stats['total_views']

    # ==================== СБРОС ====================

    def reset_progress(self, user_id: int) -> bool:
        """Полностью сбросить прогресс пользователя."""
        try:
            result = self.db.reset_progress(user_id)
            if result:
                self.clear_cache()
            return result
        except Exception as e:
            print(self.handle_error(e, "сбросе прогресса"))
            return False

    def reset_category_progress(self, user_id: int, category_key: str) -> bool:
        """Сбросить прогресс по конкретной категории."""
        visited = self.get_visited_categories(user_id)

        if category_key not in visited:
            return True

        all_visited = visited.copy()
        all_visited.remove(category_key)

        self.db.reset_progress(user_id)

        for cat in all_visited:
            self.db.mark_category_visited(user_id, cat)

        self.clear_cache()
        return True

    # ==================== ФОРМАТИРОВАНИЕ ====================

    def get_progress_text(self, user_id: int, categories: List) -> str:
        """Получить отформатированный текст прогресса."""
        visited = self.get_visited_categories(user_id)
        total = len(categories)
        percentage = self.get_completion_percentage(user_id, total)
        stats = self.get_stats(user_id)

        text = f"📊 **Ваш прогресс изучения**\n\n"
        text += f"📈 Всего категорий: {total}\n"
        text += f"✅ Изучено категорий: {len(visited)}\n"
        text += f"📊 Прогресс: {percentage}%\n\n"
        text += f"📖 Просмотрено знаков: {stats['signs_viewed']}\n"
        text += f"👁️ Всего просмотров: {stats['total_views']}\n\n"
        text += "**Изученные категории:**\n"

        for category in categories:
            if category.key in visited:
                text += f"✅ {category.title}\n"
            else:
                text += f"⏳ {category.title}\n"

        return text

    def get_progress_bar(self, percentage: float, width: int = 20) -> str:
        """Получить текстовую полосу прогресса."""
        filled = int(width * percentage / 100)
        empty = width - filled
        bar = "█" * filled + "░" * empty
        return f"`{bar}` {percentage}%"

    def get_category_status_text(self, categories: List, visited: Set[str]) -> str:
        """Получить текст статуса по категориям."""
        text = "**📂 Категории знаков:**\n\n"

        for category in categories:
            if category.key in visited:
                status = "✅ Изучено"
                icon = category.icon
            else:
                status = "⏳ Не изучено"
                icon = category.icon

            text += f"{icon} **{category.title}** - {status}\n"
            text += f"   _{category.description}_\n\n"

        return text

    # ==================== ПОСЛЕДНИЙ ПРОСМОТРЕННЫЙ ЗНАК ====================
    def save_last_viewed_sign(self, user_id: int, category_key: str, sign_index: int) -> bool:
        """Сохранить последний просмотренный знак в категории"""
        return self.db.save_last_viewed_sign(user_id, category_key, sign_index)

    def get_last_viewed_sign(self, user_id: int, category_key: str) -> int:
        """Получить последний просмотренный знак в категории"""
        return self.db.get_last_viewed_sign(user_id, category_key)