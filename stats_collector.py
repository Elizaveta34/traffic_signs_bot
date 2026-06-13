import sqlite3
from datetime import datetime, timedelta
from typing import Dict


class StatsCollector:
    """Сборщик статистики для отправки на почту"""

    def __init__(self, db_path: str):
        self.db_path = db_path

    def collect_daily_stats(self) -> str:
        """Собрать ежедневную статистику"""

        stats = self._get_stats()

        text = f"""
📊 ЕЖЕДНЕВНАЯ СТАТИСТИКА БОТА
----------------------------------------

📅 Дата: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

👥 ПОЛЬЗОВАТЕЛИ:
   • Всего пользователей: {stats['total_users']}
   • Зарегистрировано за сутки: {stats['new_users_day']}
   • Зарегистрировано за неделю: {stats['new_users_week']}
   • Активны сегодня: {stats['active_today']}
   • Активны за неделю: {stats['active_week']}
   • Удержание (месяц): {stats['retention']}%

📝 ТЕСТЫ:
   • Всего тестов: {stats['total_quizzes']}
   • Всего вопросов: {stats['total_questions']}
   • Правильных ответов: {stats['correct_answers']}
   • Средний балл: {stats['average_score']}%

💬 ОБРАТНАЯ СВЯЗЬ:
   • Всего сообщений: {stats['total_feedback']}
   • Новых (за неделю): {stats['new_feedback_week']}

----------------------------------------
Бот по изучению ПДД
        """
        return text

    def collect_weekly_stats(self) -> str:
        """Собрать еженедельную статистику"""

        stats = self._get_stats()

        text = f"""
📊 ЕЖЕНЕДЕЛЬНАЯ СТАТИСТИКА БОТА
----------------------------------------

📅 Период: {datetime.now().strftime('%d.%m.%Y')}
🏆 За всё время работы

👥 ПОЛЬЗОВАТЕЛИ:
   • Всего: {stats['total_users']}
   • Новых за неделю: {stats['new_users_week']}
   • Активных за неделю: {stats['active_week']}
   • Активных за месяц: {stats['active_month']}

📈 ДИНАМИКА:
   • Рост пользователей за неделю: {stats['growth_rate']}%
   • Конверсия в активных: {stats['conversion_rate']}%

📝 ТЕСТЫ:
   • Всего тестов: {stats['total_quizzes']}
   • Средний балл: {stats['average_score']}%
   • Лучший результат: {stats['best_score']}/{stats['best_total']} ({stats['best_percentage']}%)

💬 ОБРАТНАЯ СВЯЗЬ:
   • Всего обращений: {stats['total_feedback']}
   • Требуют ответа: {stats['pending_feedback']}

----------------------------------------
Бот по изучению ПДД
        """
        return text

    def _get_stats(self) -> Dict:
        """Собрать все статистические данные"""

        stats = {
            'total_users': 0,
            'new_users_day': 0,
            'new_users_week': 0,
            'active_today': 0,
            'active_week': 0,
            'active_month': 0,
            'retention': 0,
            'growth_rate': 0,
            'conversion_rate': 0,
            'total_quizzes': 0,
            'total_questions': 0,
            'correct_answers': 0,
            'average_score': 0,
            'best_score': 0,
            'best_total': 0,
            'best_percentage': 0,
            'total_feedback': 0,
            'new_feedback_week': 0,
            'pending_feedback': 0,
            'avg_response_time': 0
        }

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Пользователи
            cursor.execute("SELECT COUNT(*) FROM users")
            stats['total_users'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(registered_at) = DATE('now')")
            stats['new_users_day'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(registered_at) >= DATE('now', '-7 days')")
            stats['new_users_week'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(last_active) = DATE('now')")
            stats['active_today'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(last_active) >= DATE('now', '-7 days')")
            stats['active_week'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(last_active) >= DATE('now', '-30 days')")
            stats['active_month'] = cursor.fetchone()[0] or 0

            if stats['total_users'] > 0:
                stats['retention'] = round((stats['active_month'] / stats['total_users']) * 100, 1)
                stats['conversion_rate'] = round((stats['active_week'] / stats['total_users']) * 100, 1)

            # Тесты
            cursor.execute("""
                SELECT
                    COUNT(*),
                    SUM(total_questions),
                    SUM(correct_answers),
                    AVG(score_percentage),
                    MAX(correct_answers),
                    MAX(total_questions),
                    MAX(score_percentage)
                FROM quiz_sessions
            """)
            result = cursor.fetchone()

            if result and result[0]:
                stats['total_quizzes'] = result[0]
                stats['total_questions'] = result[1] or 0
                stats['correct_answers'] = result[2] or 0
                stats['average_score'] = round(result[3] or 0, 1)
                stats['best_score'] = result[4] or 0
                stats['best_total'] = result[5] or 0
                stats['best_percentage'] = round(result[6] or 0, 1)

            # Обратная связь
            cursor.execute("SELECT COUNT(*) FROM feedback")
            stats['total_feedback'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM feedback WHERE DATE(created_at) >= DATE('now', '-7 days')")
            stats['new_feedback_week'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM feedback WHERE status IN ('new', 'in_progress')")
            stats['pending_feedback'] = cursor.fetchone()[0] or 0

            # Рост пользователей
            if stats['total_users'] > stats['new_users_week']:
                stats['growth_rate'] = round((stats['new_users_week'] / (stats['total_users'] - stats['new_users_week'])) * 100, 1)

            conn.close()

        except Exception as e:
            print(f"Ошибка сбора статистики: {e}")

        return stats