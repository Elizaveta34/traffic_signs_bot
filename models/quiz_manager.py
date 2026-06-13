import random
from typing import List, Dict, Optional
from database import QuizDatabase # type: ignore
from .base_manager import BaseManager


class QuizManager(BaseManager):
    """
    Класс для управления викториной.
    Использует SignCategory для получения знаков с правильными русскими названиями.
    """

    def __init__(self, db: QuizDatabase):
        """Инициализация менеджера викторины."""
        super().__init__(db)
        self.sign_storage = None
        print(f"✅ QuizManager: инициализирован")

    def get_manager_name(self) -> str:
        return "Менеджер викторины"

    def set_sign_storage(self, sign_storage):
        """Установить хранилище знаков"""
        self.sign_storage = sign_storage
        print(f"✅ QuizManager: установлено хранилище знаков")

    def get_stats(self, user_id: int) -> Dict:
        """Получить статистику викторины пользователя."""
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

        cache_key = f"quiz_stats_{user_id}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached

        stats = self.db.get_user_statistics(user_id)
        self.set_cache(cache_key, stats, ttl=60)
        return stats

    # ==================== ОСНОВНЫЕ МЕТОДЫ ====================

    def _generate_options(self, correct_answer: str, category_key: str) -> List[str]:
        """Генерирует варианты ответов (1 правильный + 3 случайных)"""

        wrong_answers = {
            "warning": ["Предупреждающий знак", "Запрещающий знак", "Информационный знак", "Знак приоритета",
                       "Железнодорожный переезд", "Опасный поворот", "Крутой спуск", "Скользкая дорога"],
            "priority": ["Главная дорога", "Уступи дорогу", "Знак приоритета", "Предупреждающий знак",
                        "Движение без остановки запрещено", "Конец главной дороги"],
            "prohibitory": ["Запрещающий знак", "Въезд запрещен", "Остановка запрещена", "Стоянка запрещена",
                           "Обгон запрещен", "Ограничение скорости"],
            "mandatory": ["Предписывающий знак", "Движение прямо", "Движение направо", "Движение налево",
                         "Круговое движение", "Велосипедная дорожка"],
            "special": ["Знак особых предписаний", "Автомагистраль", "Пешеходный переход", "Жилая зона",
                       "Одностороннее движение", "Реверсивное движение"],
            "service": ["Знак сервиса", "Пункт питания", "Автозаправка", "Больница", "Телефон", "Отель"],
            "information": ["Информационный знак", "Пешеходный переход", "Тупик", "Схема объезда", "Парковка"],
            "additional": ["Знак дополнительной информации", "Расстояние", "Направление действия", "Зона действия"]
        }

        possible = wrong_answers.get(category_key, ["Дорожный знак", "Предупреждающий знак", "Запрещающий знак"])
        possible = [w for w in possible if w != correct_answer]

        # Если недостаточно вариантов, добавляем общие
        if len(possible) < 3:
            possible.extend(["Дорожный знак", "Предупреждающий знак", "Запрещающий знак", "Информационный знак"])

        random_wrong = random.sample(possible, min(3, len(possible)))
        options = random_wrong + [correct_answer]
        random.shuffle(options)

        return options

    def get_random_question(self, category_key: str = None) -> Optional[Dict]:
        """Получить случайный знак из storage с правильным русским названием"""
        if not self.sign_storage:
            print("❌ QuizManager: sign_storage не установлен")
            return None

        # Получаем знаки
        if category_key:
            signs = self.sign_storage.get_signs_by_category(category_key)
        else:
            signs = self.sign_storage.get_all_signs()

        if not signs:
            print(f"⚠️ Нет знаков в категории {category_key}")
            return None

        # Случайный знак
        sign = random.choice(signs)

        # Получаем название категории
        category = self.sign_storage.get_category_by_key(sign.category)
        category_title = category.title if category else sign.category

        # Генерируем варианты ответов
        options = self._generate_options(sign.name, sign.category)

        return {
            "id": sign.id,
            "image_path": sign.image_path,
            "correct_answer": sign.name,  # Уже русское название!
            "category_key": sign.category,
            "category_title": category_title,
            "explanation": f"✅ Это знак «{sign.name}» относится к категории «{category_title}».",
            "options": options
        }

    def create_quiz_session(self, num_questions: int = 10, category: str = None) -> List[Dict]:
        """Создать сессию викторины из случайных знаков"""
        num_questions = self.validate_limit(num_questions, 10, 50)

        questions = []
        for _ in range(num_questions):
            q = self.get_random_question(category)
            if q:
                questions.append(q)

        return questions

    def check_answer(self, question: Dict, answer: str) -> bool:
        """Проверить правильность ответа"""
        return question['correct_answer'] == answer

    def get_correct_answer(self, question: Dict) -> str:
        """Получить правильный ответ"""
        return question['correct_answer']

    def get_explanation(self, question: Dict) -> str:
        """Получить пояснение"""
        return question.get('explanation', 'Пояснение не добавлено.')

    def calculate_score(self, answers: List[bool]) -> Dict:
        """Рассчитать результат"""
        total = len(answers)
        correct = sum(answers)
        percentage = round((correct / total) * 100, 1) if total > 0 else 0
        return {'total': total, 'correct': correct, 'wrong': total - correct, 'percentage': percentage}

    def format_result(self, score: Dict, duration_seconds: int, category_name: str = "Все категории") -> str:
        """Форматировать результаты"""
        minutes = duration_seconds // 60
        seconds = duration_seconds % 60
        time_str = f"{minutes} мин {seconds} сек" if minutes > 0 else f"{seconds} сек"

        text = f"📊 **Результаты теста**\n\n"
        text += f"📂 Категория: {category_name}\n"
        text += f"✅ Правильных ответов: {score['correct']}/{score['total']}\n"
        text += f"📈 Процент: {score['percentage']}%\n"
        text += f"⏱️ Время: {time_str}\n\n"

        if score['percentage'] >= 80:
            text += "🏆 **Отлично!** Вы хорошо знаете знаки!\n"
        elif score['percentage'] >= 60:
            text += "👍 **Хорошо!** Но есть куда расти.\n"
        elif score['percentage'] >= 40:
            text += "📚 **Неплохо!** Повторите знаки еще раз.\n"
        else:
            text += "📖 **Нужно повторить!** Изучите знаки в разделе 'Изучать знаки'.\n"

        return text

    def get_questions_count(self) -> int:
        """Получить количество доступных вопросов"""
        if self.sign_storage:
            return len(self.sign_storage.get_all_signs())
        return 0