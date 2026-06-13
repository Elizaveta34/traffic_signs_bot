from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from typing import List, Optional

class ButtonManager:

    def __init__(self):
        # Инициализация менеджера кнопок
        self._buttons = {
            # Главное меню
            "study": "📚 Изучать знаки",
            "search": "🔍 Найти знак",
            "progress": "📊 Прогресс",
            "quiz": "📝 Тест по знакам",
            "stats": "📈 Статистика",
            "feedback": "📝 Обратная связь",
            "info": "ℹ️ Возможности бота",

            # Навигация
            "back": "⬅️ Назад",
            "next": "➡️ Далее",
            "end": "🔚 Конец",
            "menu": "🏠 Главное меню",

            # Викторина
            "quiz_start": "🎯 Начать тест",
            "quiz_stats": "📊 Моя статистика",
            "quiz_exit": "🚪 Выйти",

            # Статистика
            "stats_my": "📊 Моя статистика",
            "stats_history": "📜 История тестов",
            "stats_categories": "📂 По категориям",

            # Обратная связь
            "feedback_new": "✏️ Оставить отзыв",
            "feedback_status": "📋 Мои обращения",
        }

        print("✅ ButtonManager: инициализирован")

    # ==================== ГЛАВНОЕ МЕНЮ ====================

    def get_main_menu(self) -> InlineKeyboardMarkup:
        """Получить клавиатуру главного меню."""
        builder = InlineKeyboardBuilder()

        builder.button(text=self._buttons["study"], callback_data="browse_signs")
        builder.button(text=self._buttons["search"], callback_data="search")
        builder.button(text=self._buttons["progress"], callback_data="show_progress")
        builder.button(text=self._buttons["quiz"], callback_data="start_quiz")
        builder.button(text=self._buttons["stats"], callback_data="show_stats")
        builder.button(text=self._buttons["feedback"], callback_data="feedback_start")
        builder.button(text=self._buttons["info"], callback_data="info_bot")


        builder.adjust(2, 2, 2, 1)

        return builder.as_markup()

    # ==================== КНОПКИ ДЛЯ КАТЕГОРИЙ ====================

    def get_category_buttons(self, categories: List) -> InlineKeyboardMarkup:
        """Получить кнопки для выбора категории знаков."""
        builder = InlineKeyboardBuilder()

        for category in categories:
            builder.button(
                text=category.get_display_name(),
                callback_data=f"view_category_{category.key}_0"
            )

        # Добавляем кнопку "Главное меню" внизу
        builder.button(text=self._buttons["menu"], callback_data="back_to_menu")
        builder.adjust(1)

        return builder.as_markup()

    def get_navigation_buttons(self, category_key: str, current_index: int, total: int) -> InlineKeyboardMarkup:
        """
        Получить кнопки навигации для листания знаков.

        Кнопки:
        - Назад (к предыдущему знаку) - только если не первый знак
        - Далее (к следующему знаку) - только если не последний знак
        - Главное меню (всегда доступна)
        """
        builder = InlineKeyboardBuilder()

        # Кнопка "Назад" - только если не первый знак
        if current_index > 0:
            builder.button(
                text=self._buttons["back"],
                callback_data=f"view_sign_{category_key}_{current_index - 1}"
            )

        # Кнопка "Далее" - только если не последний знак
        if current_index < total - 1:
            builder.button(
                text=self._buttons["next"],
                callback_data=f"view_sign_{category_key}_{current_index + 1}"
            )

        # Кнопка "Главное меню" - всегда доступна
        builder.button(text=self._buttons["menu"], callback_data="back_to_menu")

        # Расположение: 2 кнопки в первом ряду, 1 во втором
        builder.adjust(2, 1)

        return builder.as_markup()

    # ==================== КНОПКИ ДЛЯ ПОИСКА ====================

    def get_search_results_buttons(self, results: List, limit: int = 10) -> InlineKeyboardMarkup:
        """Получить кнопки для выбора из результатов поиска."""
        builder = InlineKeyboardBuilder()

        for i, sign in enumerate(results[:limit]):
            # Ограничиваем длину текста кнопки
            button_text = sign.name[:50] + "..." if len(sign.name) > 50 else sign.name
            builder.button(text=button_text, callback_data=f"search_result_{i}")

        builder.button(text=self._buttons["menu"], callback_data="back_to_menu")
        builder.adjust(1)

        return builder.as_markup()

    # ==================== КНОПКИ ДЛЯ ВИКТОРИНЫ ====================

    def get_quiz_menu(self) -> InlineKeyboardMarkup:
        """Получить меню викторины."""
        builder = InlineKeyboardBuilder()

        builder.button(text=self._buttons["quiz_start"], callback_data="quiz_start")
        builder.button(text=self._buttons["quiz_stats"], callback_data="quiz_my_stats")
        builder.button(text=self._buttons["quiz_exit"], callback_data="back_to_menu")

        builder.adjust(1)

        return builder.as_markup()

    def get_quiz_answers_buttons(self, options: List[str], question_index: int) -> InlineKeyboardMarkup:
        """Получить кнопки с вариантами ответов для викторины."""
        builder = InlineKeyboardBuilder()

        for i, option in enumerate(options):
            # Ограничиваем длину текста кнопки
            button_text = option[:60] + "..." if len(option) > 60 else option
            builder.button(text=button_text, callback_data=f"quiz_answer_{question_index}_{i}")

        builder.button(text="🚪 Завершить тест", callback_data="quiz_end")
        builder.adjust(1, 1)  # Варианты по одной, кнопка выхода отдельно

        return builder.as_markup()

    # ==================== КНОПКИ ДЛЯ СТАТИСТИКИ ====================

    def get_stats_menu(self) -> InlineKeyboardMarkup:
        """Получить меню статистики."""
        builder = InlineKeyboardBuilder()

        builder.button(text=self._buttons["stats_my"], callback_data="stats_my")
        builder.button(text=self._buttons["stats_history"], callback_data="stats_history")
        builder.button(text="⬅️ Назад", callback_data="back_to_menu")

        builder.adjust(1)

        return builder.as_markup()

    def get_category_stats_buttons(self, categories: List) -> InlineKeyboardMarkup:
        """Получить кнопки для выбора категории статистики."""
        builder = InlineKeyboardBuilder()

        for category in categories:
            builder.button(
                text=category.get_display_name(),
                callback_data=f"stats_category_{category.key}"
            )

        builder.button(text="⬅️ Назад", callback_data="show_stats")
        builder.adjust(1)

        return builder.as_markup()

    # ==================== КНОПКИ ДЛЯ ПРОГРЕССА ====================

    def get_progress_menu(self) -> InlineKeyboardMarkup:
        """Получить меню прогресса."""
        builder = InlineKeyboardBuilder()


        builder.button(text=self._buttons["menu"], callback_data="back_to_menu")

        builder.adjust(1)

        return builder.as_markup()

    # ==================== КНОПКИ ДЛЯ ОБРАТНОЙ СВЯЗИ ====================

    def get_feedback_menu(self) -> InlineKeyboardMarkup:
        """Получить меню обратной связи."""
        builder = InlineKeyboardBuilder()

        builder.button(text=self._buttons["feedback_new"], callback_data="feedback_start")
        builder.button(text=self._buttons["feedback_status"], callback_data="feedback_status")
        builder.button(text="⬅️ Назад", callback_data="back_to_menu")

        builder.adjust(1)

        return builder.as_markup()

    # ==================== ВСПОМОГАТЕЛЬНЫЕ КНОПКИ ====================

    def get_back_button(self, callback_data: str = "back_to_menu") -> InlineKeyboardMarkup:
        """Получить одиночную кнопку "Назад"."""
        builder = InlineKeyboardBuilder()
        builder.button(text=self._buttons["back"], callback_data=callback_data)

        return builder.as_markup()

    def get_menu_button(self) -> InlineKeyboardMarkup:
        """Получить кнопку "Главное меню"."""
        builder = InlineKeyboardBuilder()
        builder.button(text=self._buttons["menu"], callback_data="back_to_menu")

        return builder.as_markup()

    def get_confirm_buttons(self, confirm_data: str, cancel_data: str) -> InlineKeyboardMarkup:
        """Получить кнопки подтверждения действия."""
        builder = InlineKeyboardBuilder()

        builder.button(text="✅ Да", callback_data=confirm_data)
        builder.button(text="❌ Нет", callback_data=cancel_data)

        builder.adjust(2)

        return builder.as_markup()

    # ==================== ПОЛУЧЕНИЕ ТЕКСТОВ КНОПОК ====================

    def get_button_text(self, key: str) -> str:
        """Получить текст кнопки по ключу."""
        return self._buttons.get(key, key)

    def get_all_button_texts(self) -> dict:
        """Получить все тексты кнопок."""
        return self._buttons.copy()

    def update_button_text(self, key: str, new_text: str) -> None:
        """Обновить текст кнопки."""
        if key in self._buttons:
            self._buttons[key] = new_text
            print(f"🔄 ButtonManager: обновлён текст кнопки '{key}'")