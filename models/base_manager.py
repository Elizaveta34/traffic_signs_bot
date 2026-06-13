from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime
from database import QuizDatabase # type: ignore


class BaseManager(ABC):


    def __init__(self, db: QuizDatabase):
        """
        Инициализация базового менеджера."""
        self.db = db
        self._cache: Dict[str, Any] = {}
        self._initialized_at = datetime.now()
        print(f"✅ {self.__class__.__name__}: инициализирован")

    # ==================== АБСТРАКТНЫЕ МЕТОДЫ ====================

    @abstractmethod
    def get_stats(self, user_id: int) -> Dict[str, Any]:

        pass

    @abstractmethod
    def get_manager_name(self) -> str:

        pass

    # ==================== ОБЩИЕ МЕТОДЫ ДЛЯ ВСЕХ МЕНЕДЖЕРОВ ====================

    def get_info(self) -> str:

        return f"{self.__class__.__name__} готов к работе (инициализирован {self._initialized_at.strftime('%H:%M:%S')})"

    def get_name(self) -> str:
        """Получить имя класса менеджера."""
        return self.__class__.__name__

    def clear_cache(self):
        """Очистить кэш менеджера."""
        self._cache.clear()
        print(f"🗑️ {self.__class__.__name__}: кэш очищен")

    def set_cache(self, key: str, value: Any, ttl: int = 300):

        self._cache[key] = {
            'value': value,
            'expires_at': datetime.now().timestamp() + ttl
        }

    def get_cache(self, key: str) -> Optional[Any]:

        cached = self._cache.get(key)
        if cached:
            if datetime.now().timestamp() < cached['expires_at']:
                return cached['value']
            else:
                del self._cache[key]
        return None

    def is_cache_valid(self, key: str) -> bool:

        cached = self._cache.get(key)
        if cached:
            return datetime.now().timestamp() < cached['expires_at']
        return False

    # ==================== МЕТОДЫ ДЛЯ РАБОТЫ С ПОЛЬЗОВАТЕЛЯМИ ====================

    def get_user_safe(self, user_id: int) -> Optional[Dict]:

        cache_key = f"user_{user_id}"
        cached = self.get_cache(cache_key)
        if cached:
            return cached

        user = self.db.get_user(user_id)
        if user:
            self.set_cache(cache_key, user, ttl=60)
        return user

    def update_user_activity_safe(self, user_id: int) -> bool:

        result = self.db.update_user_activity(user_id)
        if result:
            self._cache.pop(f"user_{user_id}", None)
        return result

    # ==================== МЕТОДЫ ДЛЯ ОБРАБОТКИ ОШИБОК ====================

    def handle_error(self, error: Exception, context: str = "") -> str:

        error_msg = f"❌ Ошибка в {self.__class__.__name__}"
        if context:
            error_msg += f" при {context}"
        error_msg += f": {type(error).__name__}"

        print(f"{error_msg}\n{error}")
        return "Произошла ошибка. Попробуйте позже."

    # ==================== МЕТОДЫ ДЛЯ ФОРМАТИРОВАНИЯ ====================

    def format_list(self, items: List[Any], title: str, empty_message: str = "Нет данных") -> str:

        if not items:
            return f"📭 **{title}**\n{empty_message}"

        text = f"📋 **{title}**\n\n"
        for i, item in enumerate(items, 1):
            text += f"{i}. {item}\n"
        return text

    def format_error(self, message: str) -> str:
        """Отформатировать сообщение об ошибке."""
        return f"❌ {message}"

    def format_success(self, message: str) -> str:
        """Отформатировать сообщение об успехе."""
        return f"✅ {message}"

    # ==================== МЕТОДЫ ДЛЯ ВАЛИДАЦИИ ====================

    def validate_user_id(self, user_id: int) -> bool:
        """Проверить корректность ID пользователя."""
        return isinstance(user_id, int) and user_id > 0

    def validate_limit(self, limit: int, default: int = 10, max_limit: int = 100) -> int:
        """Валидировать и ограничить лимит."""
        if not isinstance(limit, int) or limit <= 0:
            return default
        return min(limit, max_limit)

    # ==================== СТАТИСТИКА МЕНЕДЖЕРА ====================

    def get_manager_stats(self) -> Dict:
        """Получить статистику работы менеджера."""
        return {
            'name': self.__class__.__name__,
            'initialized_at': self._initialized_at.isoformat(),
            'cache_size': len(self._cache),
            'uptime_seconds': (datetime.now() - self._initialized_at).seconds
        }