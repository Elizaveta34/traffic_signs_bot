#!/usr/bin/env python3
import asyncio
import os
import time
from email_sender import EmailSender
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.client.session.aiohttp import AiohttpSession
from datetime import datetime, time, timedelta
from stats_collector import StatsCollector

from config import BotConfig
from database import QuizDatabase
from models import (
    SignCategory,
    ProgressManager,
    SearchEngine,
    QuizManager,
    StatisticsManager,
    UserManager,
    FeedbackManager
)
from handlers import ButtonManager


class SearchStates(StatesGroup):
    waiting_for_sign_name = State()
    waiting_for_category = State()


class RegisterStates(StatesGroup):
    waiting_for_name = State()


class FeedbackStates(StatesGroup):
    waiting_for_message = State()


class TrafficSignsBot:
    """Главный класс бота"""

    def __init__(self):
        print("🔹 Bot: инициализация...")

        self.config = BotConfig()
        self.bot_id = int(self.config.token.split(':')[0])
        print(f"🤖 Bot ID: {self.bot_id}")

        self.db = QuizDatabase("quiz_data.db")

        # Бизнес-классы
        self.storage = SignCategory(self.config.images_base_path)
        self.progress = ProgressManager(self.db)
        self.search = SearchEngine(self.storage.get_all_signs())
        self.quiz = QuizManager(self.db)
        self.quiz.set_sign_storage(self.storage)
        self.stats = StatisticsManager(self.db)
        self.user_manager = UserManager(self.db)
        self.feedback_manager = FeedbackManager(self.db)
        self.buttons = ButtonManager()

        self.email_sender = EmailSender(self.config)

        self.stats_collector = StatsCollector("quiz_data.db")

        # Хранилище активных сессий викторины
        self.active_quizzes = {}

        # Для удаления предыдущих сообщений при изучении знаков
        self.last_message_id = None
        self.last_chat_id = None

        # Для удаления предыдущих сообщений при тесте
        self.last_quiz_message_id = None
        self.last_quiz_chat_id = None

        # Создание бота
        self.bot = self._create_bot()
        self.dp = Dispatcher()

        # Настройка обработчиков
        self._setup_handlers()
        print("🔹 Bot: готов")

    def _create_bot(self):
        """Создает бота с прокси или без"""
        if self.config.use_proxy:
            try:
                print(f"🔧 Настройка прокси: {self.config.proxy_url}")
                session = AiohttpSession(proxy=self.config.proxy_url)
                return Bot(token=self.config.token, session=session)
            except Exception as e:
                print(f"❌ Ошибка настройки прокси: {e}")
                print("⚠️ Используем прямое соединение")
                return Bot(token=self.config.token)
        return Bot(token=self.config.token)

    def _setup_handlers(self):
        """Настройка всех обработчиков"""

        # ==================== КОМАНДЫ ====================
        self.dp.message(Command("start"))(self.cmd_start)
        self.dp.message(Command("search"))(self.cmd_search)
        self.dp.message(Command("progress"))(self.cmd_progress)
        self.dp.message(Command("quiz"))(self.cmd_quiz)
        self.dp.message(Command("stats"))(self.cmd_stats)
        self.dp.message(Command("myid"))(self.cmd_myid)
        self.dp.message(Command("debug"))(self.cmd_debug)
        self.dp.message(Command("reset"))(self.cmd_reset)
        self.dp.message(Command("feedback"))(self.cmd_feedback)
        self.dp.message(Command("sendstats"))(self.cmd_send_stats)
        # ==================== СОСТОЯНИЯ (FSM) ====================
        # Регистрация - обработчик состояния ожидания имени
        self.dp.message(RegisterStates.waiting_for_name)(self.handle_registration_name)

        # Поиск - обработчик состояния ожидания названия знака
        self.dp.message(SearchStates.waiting_for_sign_name)(self.handle_search_text)
        self.dp.message(SearchStates.waiting_for_category)(self.handle_search_text)

        # Обратная связь - обработчик состояния ожидания сообщения
        self.dp.message(FeedbackStates.waiting_for_message)(self.handle_feedback_message)

        # ==================== ОБЩИЙ ОБРАБОТЧИК ТЕКСТА ====================
        @self.dp.message(F.text)
        async def handle_other_text(message: Message):
            await message.answer(
                "❓ Я не понимаю эту команду.\n\n"
                "Используйте кнопки меню или команды:\n"
                "/start - главное меню\n"
                "/search - поиск знака\n"
                "/progress - мой прогресс\n"
                "/quiz - тест по знакам\n"
                "/stats - статистика\n"
                "/feedback - обратная связь"
            )

        # ==================== CALLBACK КНОПКИ ====================
        # Главное меню
        self.dp.callback_query(F.data == "browse_signs")(self.browse_signs)
        self.dp.callback_query(F.data == "search")(self.cmd_search_callback)
        self.dp.callback_query(F.data == "show_progress")(self.show_progress_callback)
        self.dp.callback_query(F.data == "back_to_menu")(self.back_to_menu)
        self.dp.callback_query(F.data == "back_to_categories")(self.back_to_categories)
        self.dp.callback_query(F.data == "start_quiz")(self.start_quiz_menu)
        self.dp.callback_query(F.data == "show_stats")(self.show_stats_menu)
        self.dp.callback_query(F.data == "info_bot")(self.handle_info)

        # Навигация по знакам
        self.dp.callback_query(F.data.startswith("view_category_"))(self.view_category)
        self.dp.callback_query(F.data.startswith("view_sign_"))(self.view_sign)

        # Викторина
        self.dp.callback_query(F.data == "quiz_start")(self.start_quiz)
        self.dp.callback_query(F.data == "quiz_my_stats")(self.show_my_quiz_stats)
        self.dp.callback_query(F.data == "quiz_end")(self.end_quiz)
        self.dp.callback_query(F.data.startswith("quiz_answer_"))(self.handle_quiz_answer)

        # Статистика
        self.dp.callback_query(F.data == "stats_my")(self.show_my_quiz_stats)

        # Обратная связь
        self.dp.callback_query(F.data == "feedback_start")(self.start_feedback)
        self.dp.callback_query(F.data == "feedback_status")(self.show_feedback_status)

    # ==================== РЕГИСТРАЦИЯ ====================

    async def cmd_start(self, message: Message, state: FSMContext):
        """Обработчик команды /start - всегда запрашиваем имя"""
        user_id = message.from_user.id

        await state.clear()
        await state.set_state(RegisterStates.waiting_for_name)
        await message.answer(
            "📝 **Добро пожаловать!**\n\n"
            "Как мне к вам обращаться?\n"
            "(Введите ваше имя или никнейм)\n\n"
            "💡 *Это имя будет отображаться в боте*",
            parse_mode="Markdown"
        )

    async def handle_registration_name(self, message: Message, state: FSMContext):
        """Обработка ввода имени при регистрации"""
        current_state = await state.get_state()

        if current_state != RegisterStates.waiting_for_name.state:
            return

        name = message.text.strip()
        user_id = message.from_user.id
        username = message.from_user.username

        if not name:
            await message.answer("❌ Пожалуйста, введите ваше имя.")
            return

        self.user_manager.register_user(user_id, name, username, "")
        self.user_manager.update_user_name(user_id, name)

        print(f"✅ Зарегистрирован/обновлён пользователь: {user_id} c именем {name}")

        await state.clear()
        await self.show_main_menu(message, user_id)

    async def show_main_menu(self, message: Message, user_id: int = None):
        """Показать главное меню без запроса имени"""
        if user_id is None:
            user_id = message.from_user.id

        user = self.user_manager.get_user(user_id)
        name = user.get('first_name', 'Пользователь') if user else 'Пользователь'

        markup = self.buttons.get_main_menu()
        await message.answer(
            f"🚦 **Привет, {name}!**\n\n"
            f"Я помогу тебе выучить дорожные знаки ПДД.\n"
            f"Выбери действие:",
            reply_markup=markup,
            parse_mode="Markdown"
        )

    # ==================== ОСНОВНЫЕ КОМАНДЫ ====================

    async def browse_signs(self, callback: CallbackQuery):
        """Показать категории знаков для изучения"""
        await callback.answer()
        markup = self.buttons.get_category_buttons(self.storage.get_all_categories())
        await callback.message.answer(
            "Выберите категорию:",
            reply_markup=markup
        )

    async def view_category(self, callback: CallbackQuery):
        """Показать знак в категории (с сохранением прогресса)"""
        parts = callback.data.split("_")
        category_key = parts[2]
        user_id = callback.from_user.id

        # Получаем последний просмотренный знак в этой категории
        last_index = self.progress.get_last_viewed_sign(user_id, category_key)

        # Показываем знак (с последнего сохранённого индекса)
        await self._show_sign_by_index(callback.message, category_key, last_index)
        await callback.answer()

    async def view_sign(self, callback: CallbackQuery):
        """Показать следующий/предыдущий знак"""
        parts = callback.data.split("_")
        category_key = parts[2]
        index = int(parts[3])
        await self._show_sign_by_index(callback.message, category_key, index)
        await callback.answer()

    async def _show_sign_by_index(self, message: Message, category_key: str, index: int, delete_previous: bool = True):
        """Показать знак по индексу в категории"""
        user_id = message.chat.id

        if delete_previous and hasattr(self, 'last_message_id') and self.last_message_id:
            try:
                await message.bot.delete_message(message.chat.id, self.last_message_id)
            except:
                pass

        self.progress.mark_category_visited(user_id, category_key)

        # СОХРАНЯЕМ ПОСЛЕДНИЙ ПРОСМОТРЕННЫЙ ЗНАК
        self.progress.save_last_viewed_sign(user_id, category_key, index)

        sign = self.storage.get_sign_by_index(category_key, index)
        total = self.storage.total_signs_in_category(category_key)

        if sign:
            self.progress.mark_sign_viewed(user_id, sign.name)

            markup = self.buttons.get_navigation_buttons(category_key, index, total)

            sent_message = await message.answer_photo(
                photo=FSInputFile(sign.image_path),
                caption=f"*{sign.name}*\n\n{sign.description}\n\n📊 Знак {index+1} из {total}",
                reply_markup=markup,
                parse_mode="Markdown"
            )
            self.last_message_id = sent_message.message_id
        else:
            await message.answer("❌ Знак не найден.")

    async def back_to_categories(self, callback: CallbackQuery):
        """Вернуться к списку категорий"""
        await callback.answer()
        await self.browse_signs(callback)

    # ==================== ПОИСК ====================

    async def cmd_search(self, message: Message, state: FSMContext):
        """Начать поиск знака - показать категории текстом"""
        categories = self.storage.get_all_categories()

        text = "🔍 **Поиск знака**\n\n"
        text += "Введите **название категории** или **номер**:\n\n"

        for i, cat in enumerate(categories, 1):
            text += f"{i}. {cat.icon} **{cat.title}**\n"

        text += "\n📝 **Примеры:**\n"
        text += "• Введите `1` или `Предупреждающие знаки`\n"
        text += "• Введите `2` или `Знаки приоритета`"

        await message.answer(text, parse_mode="Markdown")
        await state.set_state(SearchStates.waiting_for_category)

    async def cmd_search_callback(self, callback: CallbackQuery, state: FSMContext):
        await callback.answer()
        await self.cmd_search(callback.message, state)

    async def handle_search_text(self, message: Message, state: FSMContext):
        """Обработка текста поиска"""
        current_state = await state.get_state()

        if current_state == SearchStates.waiting_for_category.state:
            categories = self.storage.get_all_categories()
            user_input = message.text.strip()
            selected_category = None

            if user_input.isdigit():
                idx = int(user_input) - 1
                if 0 <= idx < len(categories):
                    selected_category = categories[idx]

            if not selected_category:
                for cat in categories:
                    if cat.title.lower() == user_input.lower():
                        selected_category = cat
                        break

            if not selected_category:
                cat_list = "\n".join([f"• {cat.title}" for cat in categories])
                await message.answer(
                    f"❌ Категория '{user_input}' не найдена.\n\n"
                    f"📋 **Доступные категории:**\n{cat_list}\n\n"
                    f"Введите номер или название категории."
                )
                return

            await state.update_data(search_category=selected_category.key)
            await state.set_state(SearchStates.waiting_for_sign_name)

            signs = self.storage.get_signs_by_category(selected_category.key)

            text = f"🔍 **Категория: {selected_category.title}**\n\n"
            text += f"📋 **Доступные знаки (всего {len(signs)}):**\n\n"

            for i, sign in enumerate(signs, 1):
                text += f"{i}. {sign.name}\n"
                if i == 50:
                    text += f"\n... и ещё {len(signs) - 50} знаков.\n"
                    break

            text += f"\n✏️ Введите **название знака** или **номер** из списка выше:"
            await message.answer(text, parse_mode="Markdown")
            return

        if current_state == SearchStates.waiting_for_sign_name.state:
            data = await state.get_data()
            category_key = data.get("search_category")

            if not category_key:
                await message.answer("❌ Сначала выберите категорию.")
                await state.clear()
                return

            user_input = message.text.strip()
            signs = self.storage.get_signs_by_category(category_key)
            found_sign = None

            if user_input.isdigit():
                idx = int(user_input) - 1
                if 0 <= idx < len(signs):
                    found_sign = signs[idx]

            if not found_sign:
                for sign in signs:
                    if sign.name.lower() == user_input.lower():
                        found_sign = sign
                        break

            if found_sign:
                await state.clear()
                await self._show_sign(message, found_sign)
            else:
                partial_matches = [s for s in signs if user_input.lower() in s.name.lower()]

                if partial_matches:
                    text = f"❌ **Точное совпадение не найдено.**\n\n"
                    text += f"🔍 **Возможно, вы искали:**\n\n"
                    for i, sign in enumerate(partial_matches[:10], 1):
                        text += f"{i}. {sign.name}\n"
                    text += f"\n✏️ Введите **точное название** или **номер** из списка:"
                    await message.answer(text, parse_mode="Markdown")
                else:
                    await message.answer(
                        f"❌ **Знак '{user_input}' не найден.**\n\n"
                        f"Проверьте название или введите номер знака из списка."
                    )
            return

    # ==================== ПРОГРЕСС ====================

    async def cmd_progress(self, message: Message):
        """Показать прогресс"""
        user_id = message.from_user.id

        text = self.progress.get_progress_text(user_id, self.storage.get_all_categories())
        stats = self.progress.get_stats(user_id)

        text += f"\n\n**Дополнительная статистика:**\n"
        text += f"📖 Просмотрено знаков: {stats['signs_viewed']}\n"
        text += f"👁️ Всего просмотров: {stats['total_views']}\n"

        markup = self.buttons.get_menu_button()
        await message.answer(text, reply_markup=markup, parse_mode="Markdown")

    async def show_progress_callback(self, callback: CallbackQuery):
        """Обработчик кнопки прогресса"""
        user_id = callback.from_user.id

        await callback.answer()

        text = self.progress.get_progress_text(user_id, self.storage.get_all_categories())
        stats = self.progress.get_stats(user_id)

        text += f"\n\n**Дополнительная статистика:**\n"
        text += f"📖 Просмотрено знаков: {stats['signs_viewed']}\n"
        text += f"👁️ Всего просмотров: {stats['total_views']}\n"

        markup = self.buttons.get_menu_button()
        await callback.message.answer(text, reply_markup=markup, parse_mode="Markdown")

    async def back_to_menu(self, callback: CallbackQuery, state: FSMContext):
        """Вернуться в главное меню"""
        await callback.answer()
        await state.clear()
        await self.show_main_menu(callback.message, callback.from_user.id)

    async def back_to_categories(self, callback: CallbackQuery):
        await callback.answer()
        await self.browse_signs(callback)

    async def cmd_debug(self, message: Message):
        """Диагностическая информация"""
        user_id = message.from_user.id

        text = f"🔍 **Диагностика**\n\n"
        text += f"🆔 Ваш ID: `{user_id}`\n"
        text += f"🤖 Bot ID: `{self.bot_id}`\n"
        text += f"👤 Имя: {message.from_user.first_name}\n"
        text += f"🧑 Username: @{message.from_user.username}\n"
        text += f"🌐 Прокси: {'✅ Включен' if self.config.use_proxy else '❌ Выключен'}\n"
        text += f"📍 {self.config.proxy_host}:{self.config.proxy_port}\n\n"

        my_visited = self.progress.get_visited_categories(user_id)
        text += f"\n✅ **Ваши посещенные категории:** {', '.join(my_visited) if my_visited else 'нет'}"

        await message.answer(text, parse_mode="Markdown")

    async def cmd_reset(self, message: Message):
        """Сбросить прогресс пользователя"""
        user_id = message.from_user.id
        self.progress.reset_progress(user_id)
        await message.answer(f"✅ Прогресс сброшен для пользователя `{user_id}`", parse_mode="Markdown")

    async def cmd_myid(self, message: Message):
        """Показать ID пользователя"""
        user_id = message.from_user.id
        await message.answer(
            f"🆔 **Ваш Telegram ID:** `{user_id}`\n"
            f"🤖 **Bot ID:** `{self.bot_id}`",
            parse_mode="Markdown"
        )

    # ==================== ОБРАТНАЯ СВЯЗЬ ====================

    async def cmd_feedback(self, message: Message, state: FSMContext):
        """Обработчик команды /feedback"""
        await state.set_state(FeedbackStates.waiting_for_message)

        markup = self.buttons.get_back_button("back_to_menu")
        await message.answer(
            "📝 **Обратная связь**\n\n"
            "Напишите ваше сообщение (отзыв, предложение, сообщение об ошибке).\n\n"
            "Я передам его разработчику.\n"
            "Спасибо за помощь в улучшении бота! 🙏",
            reply_markup=markup,
            parse_mode="Markdown"
        )

    async def start_feedback(self, callback: CallbackQuery, state: FSMContext):
        await callback.answer()
        await self.cmd_feedback(callback.message, state)

    async def handle_feedback_message(self, message: Message, state: FSMContext):
        """Обработка текста обратной связи"""
        current_state = await state.get_state()

        if current_state != FeedbackStates.waiting_for_message.state:
            return

        text = message.text.strip()

        # Сохраняем в БД
        feedback_id = self.feedback_manager.save_feedback(
            user_id=message.from_user.id,
            username=message.from_user.username,
            user_name=message.from_user.first_name,
            message=text
        )

        # ОТПРАВЛЯЕМ НА EMAIL
        await self.email_sender.send_feedback_notification(
            user_id=message.from_user.id,
            username=message.from_user.username,
            user_name=message.from_user.first_name,
            message=text,
            feedback_id=feedback_id if feedback_id > 0 else None
        )

        await state.clear()

        markup = self.buttons.get_menu_button()
        await message.answer(
            "✅ **Спасибо за обратную связь!**\n\n"
            "Ваше сообщение отправлено разработчику.\n"
            "Если вы сообщили об ошибке, мы постараемся исправить её в ближайшее время.",
            reply_markup=markup,
            parse_mode="Markdown"
        )

    async def show_feedback_status(self, callback: CallbackQuery):
        """Показать статус обратной связи пользователя"""
        await callback.answer()

        user_id = callback.from_user.id
        feedback_list = self.feedback_manager.get_feedback_by_user(user_id, limit=10)

        if not feedback_list:
            await callback.message.answer(
                "📭 **Ваши обращения**\n\n"
                "У вас пока нет отправленных обращений.\n\n"
                "Чтобы оставить отзыв, нажмите '✏️ Обратная связь' в меню.",
                parse_mode="Markdown"
            )
            return

        text = "📋 **Ваши обращения:**\n\n"

        for fb in feedback_list:
            status_icon = {
                'new': '🆕',
                'in_progress': '🔄',
                'resolved': '✅',
                'rejected': '❌'
            }.get(fb['status'], '📝')

            text += f"{status_icon} #{fb['id']} - {fb['created_at'][:16]}\n"
            text += f"   {fb['message'][:50]}...\n"
            text += f"   Статус: {fb['status']}\n\n"

        markup = self.buttons.get_menu_button()
        await callback.message.answer(text, reply_markup=markup, parse_mode="Markdown")

    # ==================== ИНФОРМАЦИЯ ====================

    async def handle_info(self, callback: CallbackQuery):
        """Информация о боте"""
        await callback.answer()

        user_count = self.user_manager.get_user_count()

        await callback.message.answer(
            "ℹ️ **О боте**\n\n"
            "Бот помогает изучать дорожные знаки ПДД:\n"
            "• 📚 8 категорий знаков\n"
            "• 🖼️ Изображения каждого знака\n"
            "• 🔍 Поиск по названию\n"
            "• 📊 Отслеживание прогресса\n"
            "• 📝 Тест по знакам\n"
            "• 📈 Статистика тестов\n"
            "• 📝 Обратная связь\n\n"
            "Разработано для подготовки к экзаменам в ГИБДД",
            parse_mode="Markdown"
        )

    async def _show_sign(self, message: Message, sign):
        """Показать знак"""
        self.progress.mark_sign_viewed(message.chat.id, sign.name)
        markup = self.buttons.get_menu_button()

        await message.answer_photo(
            photo=FSInputFile(sign.image_path),
            caption=sign.get_full_info(),
            reply_markup=markup,
            parse_mode="Markdown"
        )

    # ==================== ВИКТОРИНА ====================

    async def cmd_quiz(self, message: Message):
        """Обработчик команды /quiz"""
        await self.start_quiz_menu(message)

    async def start_quiz_menu(self, callback_or_message):
        """Показать меню викторины"""
        if isinstance(callback_or_message, CallbackQuery):
            await callback_or_message.answer()
            message = callback_or_message.message
        else:
            message = callback_or_message

        markup = self.buttons.get_quiz_menu()

        user_stats = self.stats.get_stats(message.chat.id)

        text = f"📝 **Тест по дорожным знакам**\n\n"
        text += f"Вам будет показано **10 случайных знаков**.\n"
        text += f"Нужно выбрать правильное название знака.\n\n"
        text += f"📊 **Ваша статистика:**\n"
        text += f"• Всего тестов: {user_stats['total_sessions']}\n"
        text += f"• Всего вопросов: {user_stats['total_questions']}\n"
        text += f"• Правильных ответов: {user_stats['total_correct']}\n"
        if user_stats['total_questions'] > 0:
            text += f"• Средний балл: {user_stats['average_score']:.1f}%"

        await message.answer(text, reply_markup=markup, parse_mode="Markdown")

    async def start_quiz(self, callback: CallbackQuery):
        """Начать тест (обработчик кнопки "Начать тест")"""
        await callback.answer()
        await self._start_quiz(callback.from_user.id, callback.message, "all", num_questions=10)

    async def _start_quiz(self, user_id: int, message: Message, category: str, num_questions: int = 10):
        """Внутренний метод запуска викторины"""
        from aiogram.types import InputMediaPhoto

        # sign_storage уже установлен в QuizManager, поэтому не нужно передавать отдельно
        questions = self.quiz.create_quiz_session(num_questions, category if category != "all" else None)

        self.active_quizzes[user_id] = {
            "questions": questions,
            "current_index": 0,
            "score": 0,
            "total": len(questions),
            "category": category,
            "category_name": "Все категории" if category == "all" else self.db.get_category_title(category),
            "session_id": None,
            "start_time": time.time()
        }

        await self._send_quiz_question(message, user_id)

    async def _send_quiz_question(self, message: Message, user_id: int):
        """Отправить текущий вопрос викторины"""
        from aiogram.types import InputMediaPhoto

        quiz_data = self.active_quizzes.get(user_id)
        if not quiz_data:
            return

        current_index = quiz_data["current_index"]
        questions = quiz_data["questions"]

        if current_index >= len(questions):
            await self._end_quiz_and_show_results(message, user_id)
            return

        question = questions[current_index]

        if not os.path.exists(question["image_path"]):
            await message.answer(f"❌ Изображение не найдено, пропускаем...")
            quiz_data["current_index"] += 1
            await self._send_quiz_question(message, user_id)
            return

        photo = FSInputFile(question["image_path"])
        caption = f"📝 **Вопрос {current_index + 1} из {quiz_data['total']}**\n\n"
        caption += f"❓ **Как называется этот дорожный знак?**"

        builder = InlineKeyboardBuilder()
        for i, option in enumerate(question["options"]):
            builder.button(text=option, callback_data=f"quiz_answer_{current_index}_{i}")
        builder.button(text="🚪 Завершить тест", callback_data="quiz_end")
        builder.adjust(1, 1)

        if current_index == 0 or self.last_quiz_message_id is None:
            sent_message = await message.answer_photo(
                photo=photo,
                caption=caption,
                reply_markup=builder.as_markup(),
                parse_mode="Markdown"
            )
            self.last_quiz_message_id = sent_message.message_id
            self.last_quiz_chat_id = message.chat.id
        else:
            await message.bot.edit_message_media(
                chat_id=self.last_quiz_chat_id,
                message_id=self.last_quiz_message_id,
                media=InputMediaPhoto(
                    media=photo,
                    caption=caption,
                    parse_mode="Markdown"
                ),
                reply_markup=builder.as_markup()
            )

    async def handle_quiz_answer(self, callback: CallbackQuery):
        """Обработка ответа на вопрос викторины"""
        user_id = callback.from_user.id
        quiz_data = self.active_quizzes.get(user_id)

        if not quiz_data:
            await callback.answer("❌ Тест не активен")
            return

        parts = callback.data.split("_")
        if len(parts) != 4:
            await callback.answer("❌ Ошибка формата")
            return

        try:
            question_index = int(parts[2])
            answer_index = int(parts[3])
        except ValueError:
            await callback.answer("❌ Ошибка данных")
            return

        current_index = quiz_data["current_index"]

        if question_index != current_index:
            await callback.answer("⏳ Это уже отвеченный вопрос!")
            return

        question = quiz_data["questions"][question_index]
        selected_answer = question["options"][answer_index]
        is_correct = (selected_answer == question["correct_answer"])

        if is_correct:
            quiz_data["score"] += 1
            await callback.answer(f"✅ Правильно! +1 балл", show_alert=True)
        else:
            await callback.answer(f"❌ Неправильно!\nПравильный ответ: {question['correct_answer']}", show_alert=True)

        quiz_data["current_index"] += 1

        if quiz_data["current_index"] >= quiz_data["total"]:
            await self._end_quiz_and_show_results(callback.message, user_id)
        else:
            await self._send_quiz_question(callback.message, user_id)

    async def _end_quiz_and_show_results(self, message: Message, user_id: int):
        """Завершить викторину и показать результаты"""
        quiz_data = self.active_quizzes.pop(user_id, None)

        if not quiz_data:
            return

        total = quiz_data["total"]
        score = quiz_data["score"]
        duration = int(time.time() - quiz_data["start_time"])

        self.stats.save_quiz_result(
            user_id=user_id,
            category=quiz_data["category_name"],
            total_questions=total,
            correct_answers=score,
            duration_seconds=duration
        )

        percentage = round((score / total) * 100, 1)

        text = f"📊 **Результаты теста**\n\n"
        text += f"✅ Правильных ответов: {score}/{total}\n"
        text += f"📈 Процент: {percentage}%\n"
        text += f"⏱️ Время: {duration} сек.\n\n"

        if percentage >= 80:
            text += "🏆 **Отлично!**\n"
        elif percentage >= 60:
            text += "👍 **Хорошо!**\n"
        elif percentage >= 40:
            text += "📚 **Неплохо!**\n"
        else:
            text += "📖 **Нужно повторить!**\n"

        markup = self.buttons.get_menu_button()

        self.last_quiz_message_id = None
        self.last_quiz_chat_id = None

        await message.answer(text, reply_markup=markup, parse_mode="Markdown")

    async def end_quiz(self, callback: CallbackQuery, state: FSMContext):
        """Принудительное завершение теста"""
        user_id = callback.from_user.id

        if user_id in self.active_quizzes:
            del self.active_quizzes[user_id]
            self.last_quiz_message_id = None
            self.last_quiz_chat_id = None
            await callback.answer("✅ Тест завершен", show_alert=True)
            await self.back_to_menu(callback, state)
        else:
            await callback.answer("❌ Тест не активен")

    # ==================== СТАТИСТИКА ====================

    async def cmd_stats(self, message: Message):
        """Обработчик команды /stats"""
        await self.show_stats_menu(message)

    async def show_stats_menu(self, callback_or_message):
        """Показать меню статистики - сразу показываем статистику"""
        if isinstance(callback_or_message, CallbackQuery):
            await callback_or_message.answer()
            message = callback_or_message.message
            await self.show_my_quiz_stats(callback_or_message)  # ← сразу показываем статистику
        else:
            message = callback_or_message
            # Если это команда /stats, то показываем через отдельный вызов
            # Нужно создать временный callback
            class FakeCallback:
                def __init__(self, message):
                    self.message = message
                    self.from_user = message.from_user
                async def answer(self):
                    pass

            fake_callback = FakeCallback(message)
            await self.show_my_quiz_stats(fake_callback)

    async def show_my_quiz_stats(self, callback: CallbackQuery):
        """Показать мою статистику викторины"""
        user_id = callback.from_user.id
        await callback.answer()

        stats = self.stats.get_stats(user_id)

        text = f"📊 **Ваша статистика**\n\n"
        text += f"• Всего тестов: {stats['total_sessions']}\n"
        text += f"• Всего вопросов: {stats['total_questions']}\n"
        text += f"• Правильных ответов: {stats['total_correct']}\n"

        if stats['total_questions'] > 0:
            text += f"• Средний балл: {stats['average_score']:.1f}%\n"

        if stats['recent_sessions']:
            text += f"\n🕐 **Последние 5 тестов:**\n"
            for session in stats['recent_sessions']:
                text += f"• {session['category']}: {session['correct']}/{session['total']} ({session['percentage']:.0f}%)\n"

        # Кнопка "Главное меню" вместо "Назад"
        markup = self.buttons.get_menu_button()
        await callback.message.answer(text, reply_markup=markup, parse_mode="Markdown")

    # ==================== ОТПРАВКА СТАТИСТИКИ ====================

    async def cmd_send_stats(self, message: Message):
        """Отправить статистику вручную (только для админа)"""
        user_id = message.from_user.id

        # Проверяем, есть ли у пользователя права администратора
        # В config.py нужно добавить admin_id
        if not hasattr(self.config, 'admin_id') or user_id != self.config.admin_id:
            await message.answer("❌ У вас нет прав для этой команды")
            return

        stats_text = self.stats_collector.collect_daily_stats()
        await self.email_sender.send_statistics_report(stats_text)
        await message.answer("✅ Статистика отправлена на почту!")

    async def run(self):
        """Запуск бота"""
        print("🤖 Бот запущен...")
        print(f"🤖 Bot ID: {self.bot_id}")
        print(f"📊 Всего знаков: {len(self.storage.get_all_signs())}")
        print(f"📝 Всего вопросов в тесте: {self.quiz.get_questions_count()}")

        if self.config.use_proxy:
            print(f"🌐 Используется прокси: {self.config.proxy_url}")
        if self.config.auto_stats_enabled:
            asyncio.create_task(self._schedule_stats())
        await self.dp.start_polling(self.bot, skip_updates=self.config.skip_updates)

    async def _schedule_stats(self):
        """Планировщик отправки статистики"""
        while True:
            now = datetime.now()
            target_time = datetime.strptime(self.config.stats_send_time, "%H:%M").time()
            target_datetime = datetime.combine(now.date(), target_time)

            if now >= target_datetime:
                target_datetime += timedelta(days=1)

            wait_seconds = (target_datetime - now).total_seconds()
            await asyncio.sleep(wait_seconds)

            # Отправляем статистику
            stats_text = self.stats_collector.collect_daily_stats()
            await self.email_sender.send_statistics_report(stats_text)
            print(f"📊 Статистика отправлена в {datetime.now().strftime('%H:%M')}")

async def main():
    bot = TrafficSignsBot()
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())
