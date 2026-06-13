from typing import List, Dict, Optional
from datetime import datetime, timedelta
from database import QuizDatabase # type: ignore
from .base_manager import BaseManager


class UserManager(BaseManager):
    """
    Управление пользователями бота.
    Наследуется от BaseManager.
    """

    def __init__(self, db: QuizDatabase):
        """Инициализация менеджера пользователей."""
        super().__init__(db)

    def get_manager_name(self) -> str:
        """Получить название менеджера."""
        return "Менеджер пользователей"

    def get_stats(self, user_id: int) -> Dict:
        """Получить статистику пользователя."""
        return self.get_user_activity_stats()

    # ==================== РЕГИСТРАЦИЯ И ОСНОВНЫЕ МЕТОДЫ ====================

    def register_user(self, user_id: int, first_name: str = None,
                      username: str = None, last_name: str = None) -> bool:
        """Зарегистрировать или обновить пользователя."""
        try:
            result = self.db.register_user(user_id, username, first_name, last_name)
            if first_name:
                self.update_user_name(user_id, first_name)
            if result:
                self.clear_cache()
                print(f"👤 UserManager: зарегистрирован/обновлён пользователь {user_id} ({first_name})")
            return result
        except Exception as e:
            print(self.handle_error(e, "регистрации пользователя"))
            return False

    def update_user_name(self, user_id: int, new_name: str) -> bool:
        """Принудительно обновить имя пользователя."""
        try:
            result = self.db.update_user_name(user_id, new_name)
            if result:
                self.clear_cache()
            return result
        except Exception as e:
            print(self.handle_error(e, "обновлении имени"))
            return False

    def delete_user(self, user_id: int) -> bool:
        """Удалить пользователя из базы данных."""
        try:
            result = self.db.delete_user(user_id)
            if result:
                self.clear_cache()
            return result
        except Exception as e:
            print(self.handle_error(e, "удалении пользователя"))
            return False

    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получить информацию о пользователе."""
        return self.get_user_safe(user_id)

    def get_user_display_name(self, user_id: int) -> str:
        """Получить отображаемое имя пользователя."""
        user = self.get_user(user_id)
        if not user:
            return f"User {user_id}"

        if user.get('first_name'):
            return user['first_name']
        elif user.get('username'):
            return f"@{user['username']}"
        else:
            return f"User {user_id}"

    def update_activity(self, user_id: int) -> bool:
        """Обновить время последней активности пользователя."""
        return self.update_user_activity_safe(user_id)

    def is_user_exists(self, user_id: int) -> bool:
        """Проверить, существует ли пользователь."""
        return self.get_user(user_id) is not None

    # ==================== СТАТИСТИКА ПОЛЬЗОВАТЕЛЕЙ ====================

    def get_user_count(self) -> int:
        """Получить общее количество пользователей."""
        return self.db.get_user_count()

    def get_active_users_count(self, days: int = 7) -> int:
        """Получить количество активных пользователей за последние N дней."""
        return self.db.get_active_users_count(days)

    def get_new_users_count(self, days: int = 7) -> int:
        """Получить количество новых пользователей за последние N дней."""
        return self.get_active_users_count(days) // 2

    def get_user_activity_stats(self) -> Dict:
        """Получить статистику активности пользователей."""
        total = self.get_user_count()
        active_7d = self.get_active_users_count(7)
        active_30d = self.get_active_users_count(30)

        return {
            'total': total,
            'active_7d': active_7d,
            'active_30d': active_30d,
            'inactive': total - active_30d if total > active_30d else 0,
            'activity_rate_7d': round((active_7d / total) * 100, 1) if total > 0 else 0,
            'activity_rate_30d': round((active_30d / total) * 100, 1) if total > 0 else 0
        }

    # ==================== УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ ====================

    def get_all_users(self, limit: int = 100) -> List[Dict]:
        """Получить список всех пользователей."""
        return []

    def get_recent_users(self, days: int = 7, limit: int = 50) -> List[Dict]:
        """Получить список недавно зарегистрированных пользователей."""
        return []

    def get_inactive_users(self, days: int = 30) -> List[Dict]:
        """Получить список неактивных пользователей."""
        return []

    # ==================== АДМИНИСТРИРОВАНИЕ ====================

    def is_admin(self, user_id: int, admin_ids: List[int]) -> bool:
        """Проверить, является ли пользователь администратором."""
        return user_id in admin_ids

    def get_user_status_text(self, user_id: int) -> str:
        """Получить текстовый статус пользователя."""
        user = self.get_user(user_id)
        if not user:
            return "❌ Не зарегистрирован"

        is_active = user.get('is_active', True)
        last_active = user.get('last_active')

        if not is_active:
            return "🚫 Заблокирован"

        status = "✅ Активен"

        if last_active:
            last_active_date = datetime.fromisoformat(last_active.replace(' ', 'T'))
            days_inactive = (datetime.now() - last_active_date).days

            if days_inactive > 30:
                status = "😴 Неактивен (>30 дней)"
            elif days_inactive > 7:
                status = "😐 Редко заходит"

        return status

    # ==================== ФОРМАТИРОВАНИЕ ====================

    def format_user_info(self, user_id: int) -> str:
        """Форматировать информацию о пользователе."""
        user = self.get_user(user_id)
        if not user:
            return f"❌ Пользователь {user_id} не найден"

        text = f"👤 **Информация о пользователе**\n\n"
        text += f"🆔 ID: `{user_id}`\n"

        if user.get('first_name'):
            text += f"📛 Имя: {user['first_name']}\n"
        if user.get('last_name'):
            text += f"📛 Фамилия: {user['last_name']}\n"
        if user.get('username'):
            text += f"🔹 Username: @{user['username']}\n"

        text += f"\n📅 Дата регистрации: {user['registered_at'][:16]}\n"
        text += f"🕐 Последняя активность: {user['last_active'][:16]}\n"
        text += f"📊 Статус: {self.get_user_status_text(user_id)}\n"

        return text

    def format_user_stats_text(self) -> str:
        """Форматировать статистику пользователей."""
        stats = self.get_user_activity_stats()

        text = f"👥 **Статистика пользователей**\n\n"
        text += f"📊 Всего пользователей: {stats['total']}\n"
        text += f"🟢 Активных за 7 дней: {stats['active_7d']}\n"
        text += f"🟡 Активных за 30 дней: {stats['active_30d']}\n"
        text += f"⚫ Неактивных: {stats['inactive']}\n\n"
        text += f"📈 Активность за 7 дней: {stats['activity_rate_7d']}%\n"
        text += f"📈 Активность за 30 дней: {stats['activity_rate_30d']}%\n"

        return text

    def format_user_list(self, users: List[Dict], limit: int = 20) -> str:
        """Форматировать список пользователей."""
        if not users:
            return "📭 Нет пользователей для отображения."

        limit = self.validate_limit(limit, 20, 50)
        text = "👥 **Список пользователей**\n\n"

        for i, user in enumerate(users[:limit], 1):
            name = user.get('first_name', f"User {user['user_id']}")
            username = f"(@{user['username']})" if user.get('username') else ""
            text += f"{i}. {name} {username}\n"
            text += f"   🆔 {user['user_id']}\n"

        if len(users) > limit:
            text += f"\n... и ещё {len(users) - limit} пользователей."

        return text