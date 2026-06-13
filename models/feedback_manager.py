from typing import List, Dict, Optional
from datetime import datetime
from database import QuizDatabase # type: ignore
from .base_manager import BaseManager


class FeedbackManager(BaseManager):
    """
    Управление обратной связью от пользователей.
    Наследуется от BaseManager.
    """

    def __init__(self, db: QuizDatabase):
        """Инициализация менеджера обратной связи."""
        super().__init__(db)

    def get_manager_name(self) -> str:
        """Получить название менеджера."""
        return "Менеджер обратной связи"

    def get_stats(self, user_id: int) -> Dict:
        """Получить статистику обратной связи пользователя."""
        feedback_list = self.get_feedback_by_user(user_id, limit=100)
        return {
            'total': len(feedback_list),
            'new': len([f for f in feedback_list if f['status'] == 'new']),
            'in_progress': len([f for f in feedback_list if f['status'] == 'in_progress']),
            'resolved': len([f for f in feedback_list if f['status'] == 'resolved']),
            'rejected': len([f for f in feedback_list if f['status'] == 'rejected'])
        }

    # ==================== ОСНОВНЫЕ МЕТОДЫ ====================

    def save_feedback(self, user_id: int, username: str, user_name: str, message: str) -> int:
        """Сохранить обратную связь от пользователя."""
        if not message or not message.strip():
            return -1

        try:
            feedback_id = self.db.save_feedback(user_id, username, user_name, message.strip())
            if feedback_id > 0:
                print(f"📝 FeedbackManager: сохранено сообщение #{feedback_id} от user_id={user_id}")
                self.clear_cache()
            return feedback_id
        except Exception as e:
            print(self.handle_error(e, "сохранении обратной связи"))
            return -1

    def get_all_feedback(self, status: str = None, limit: int = 50) -> List[Dict]:
        """Получить список всех сообщений обратной связи."""
        limit = self.validate_limit(limit, 50, 200)
        return self.db.get_feedback_list(status, limit)

    def get_new_feedback(self, limit: int = 50) -> List[Dict]:
        """Получить только новые (необработанные) сообщения."""
        limit = self.validate_limit(limit, 50, 200)
        return self.db.get_feedback_list('new', limit)

    def get_feedback_by_user(self, user_id: int, limit: int = 20) -> List[Dict]:
        """Получить все сообщения конкретного пользователя."""
        all_feedback = self.get_all_feedback(limit=limit)
        return [f for f in all_feedback if f['user_id'] == user_id]

    def update_status(self, feedback_id: int, status: str, admin_response: str = None) -> bool:
        """Обновить статус сообщения обратной связи."""
        valid_statuses = ['new', 'in_progress', 'resolved', 'rejected']

        if status not in valid_statuses:
            print(f"❌ FeedbackManager: неверный статус '{status}'")
            return False

        try:
            result = self.db.update_feedback_status(feedback_id, status, admin_response)
            if result:
                self.clear_cache()
                print(f"📝 FeedbackManager: сообщение #{feedback_id} обновлено -> {status}")
            return result
        except Exception as e:
            print(self.handle_error(e, "обновлении статуса"))
            return False

    def resolve_feedback(self, feedback_id: int, admin_response: str = None) -> bool:
        """Отметить сообщение как решённое."""
        return self.update_status(feedback_id, 'resolved', admin_response)

    def reject_feedback(self, feedback_id: int, admin_response: str = None) -> bool:
        """Отметить сообщение как отклонённое."""
        return self.update_status(feedback_id, 'rejected', admin_response)

    def start_processing(self, feedback_id: int) -> bool:
        """Отметить сообщение как 'в работе'."""
        return self.update_status(feedback_id, 'in_progress')

    # ==================== СТАТИСТИКА ====================

    def get_statistics(self) -> Dict:
        """Получить общую статистику по обратной связи."""
        all_feedback = self.get_all_feedback(limit=1000)

        stats = {
            'total': len(all_feedback),
            'new': 0,
            'in_progress': 0,
            'resolved': 0,
            'rejected': 0,
            'by_user': {}
        }

        for fb in all_feedback:
            status = fb['status']
            user_id = fb['user_id']

            if status == 'new':
                stats['new'] += 1
            elif status == 'in_progress':
                stats['in_progress'] += 1
            elif status == 'resolved':
                stats['resolved'] += 1
            elif status == 'rejected':
                stats['rejected'] += 1

            if user_id not in stats['by_user']:
                stats['by_user'][user_id] = 0
            stats['by_user'][user_id] += 1

        return stats

    def get_unresolved_count(self) -> int:
        """Получить количество необработанных сообщений."""
        stats = self.get_statistics()
        return stats['new'] + stats['in_progress']

    # ==================== ФОРМАТИРОВАНИЕ ====================

    def format_feedback_message(self, feedback: Dict) -> str:
        """Форматировать сообщение обратной связи для отображения."""
        status_icons = {
            'new': '🆕',
            'in_progress': '🔄',
            'resolved': '✅',
            'rejected': '❌'
        }

        icon = status_icons.get(feedback['status'], '📝')

        text = f"{icon} **Сообщение #{feedback['id']}**\n"
        text += f"👤 От: {feedback['user_name']} (@{feedback['username'] or 'нет username'})\n"
        text += f"🆔 ID: `{feedback['user_id']}`\n"
        text += f"📅 Дата: {feedback['created_at'][:16]}\n"
        text += f"📊 Статус: {feedback['status']}\n\n"
        text += f"📝 **Текст:**\n{feedback['message']}\n"

        if feedback.get('admin_response'):
            text += f"\n💬 **Ответ администратора:**\n{feedback['admin_response']}\n"

        return text

    def format_feedback_list(self, feedback_list: List[Dict], show_details: bool = False) -> str:
        """Форматировать список сообщений для отображения."""
        if not feedback_list:
            return "📭 Нет сообщений для отображения."

        status_icons = {
            'new': '🆕',
            'in_progress': '🔄',
            'resolved': '✅',
            'rejected': '❌'
        }

        lines = []

        for fb in feedback_list:
            icon = status_icons.get(fb['status'], '📝')

            if show_details:
                line = f"{icon} #{fb['id']} | {fb['user_name']} | {fb['created_at'][:16]}"
            else:
                line = f"{icon} #{fb['id']} - {fb['user_name']} - {fb['created_at'][:10]}"

            lines.append(line)

        return "\n".join(lines)

    def get_status_text(self, feedback_id: int) -> str:
        """Получить текстовое описание статуса сообщения."""
        all_feedback = self.get_all_feedback(limit=100)

        for fb in all_feedback:
            if fb['id'] == feedback_id:
                status = fb['status']
                status_texts = {
                    'new': '🆕 Новое (ожидает обработки)',
                    'in_progress': '🔄 В работе (администратор уже смотрит)',
                    'resolved': '✅ Решено (проблема устранена)',
                    'rejected': '❌ Отклонено (не является проблемой)'
                }
                return status_texts.get(status, f'📊 Статус: {status}')

        return "❌ Сообщение не найдено"

    def get_admin_report(self) -> str:
        """Сформировать отчёт для администратора."""
        stats = self.get_statistics()

        text = "📊 **Отчёт по обратной связи**\n\n"
        text += f"📝 Всего сообщений: {stats['total']}\n"
        text += f"🆕 Новых: {stats['new']}\n"
        text += f"🔄 В работе: {stats['in_progress']}\n"
        text += f"✅ Решено: {stats['resolved']}\n"
        text += f"❌ Отклонено: {stats['rejected']}\n\n"

        if stats['by_user']:
            text += "👥 **Активные пользователи:**\n"
            sorted_users = sorted(stats['by_user'].items(), key=lambda x: x[1], reverse=True)
            for user_id, count in sorted_users[:5]:
                text += f"• Пользователь {user_id}: {count} сообщ.\n"

        return text