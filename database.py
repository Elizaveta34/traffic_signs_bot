import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple


class QuizDatabase:
    """
    Класс для работы с базой данных.
    """

    def __init__(self, db_path: str = "quiz_data.db"):
        self.db_path = db_path
        self._init_all_tables()
        self._init_default_data()

    # ==================== ИНИЦИАЛИЗАЦИЯ ====================

    def _init_all_tables(self):
        """Инициализация ВСЕХ таблиц базы данных"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Категории викторины
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    icon TEXT DEFAULT '📚'
                )
            """)

            # Прогресс по категориям
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS category_progress (
                    user_id INTEGER,
                    category_key TEXT,
                    visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed BOOLEAN DEFAULT 0,
                    PRIMARY KEY (user_id, category_key)
                )
            """)

            # Прогресс по знакам
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sign_progress (
                    user_id INTEGER,
                    sign_name TEXT,
                    viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    times_viewed INTEGER DEFAULT 1,
                    PRIMARY KEY (user_id, sign_name)
                )
            """)

            # Сессии викторины
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_sessions (
                    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    category TEXT,
                    total_questions INTEGER,
                    correct_answers INTEGER,
                    score_percentage REAL,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    duration_seconds INTEGER
                )
            """)

            # Ответы на вопросы
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_answers (
                    answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    user_id INTEGER,
                    question_index INTEGER,
                    question_text TEXT,
                    user_answer TEXT,
                    correct_answer TEXT,
                    is_correct BOOLEAN,
                    answer_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES quiz_sessions(session_id)
                )
            """)

            # Статистика по категориям
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_category_stats (
                    user_id INTEGER,
                    category TEXT,
                    total_questions INTEGER DEFAULT 0,
                    correct_answers INTEGER DEFAULT 0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, category)
                )
            """)

            # Общая статистика пользователя
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_user_stats (
                    user_id INTEGER PRIMARY KEY,
                    total_sessions INTEGER DEFAULT 0,
                    total_questions INTEGER DEFAULT 0,
                    total_correct INTEGER DEFAULT 0,
                    best_score INTEGER DEFAULT 0,
                    worst_score INTEGER DEFAULT 0,
                    average_score REAL DEFAULT 0,
                    last_quiz_date TIMESTAMP
                )
            """)

            # Пользователи
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    is_admin BOOLEAN DEFAULT 0
                )
            """)

            # Обратная связь
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    username TEXT,
                    user_name TEXT,
                    message TEXT NOT NULL,
                    status TEXT DEFAULT 'new',
                    admin_response TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)

            # Последний просмотренный знак
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS last_viewed_sign (
                    user_id INTEGER,
                    category_key TEXT,
                    sign_index INTEGER,
                    viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, category_key)
                )
            """)

            conn.commit()
            conn.close()
            print(f"✅ База данных инициализирована: {self.db_path}")

        except Exception as e:
            print(f"❌ Ошибка инициализации БД: {e}")

    def _init_default_data(self):
        """Заполняет базу начальными данными (категории)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM quiz_categories")
        if cursor.fetchone()[0] == 0:
            categories = [
                ("warning", "Предупреждающие знаки", "Предупреждают о приближении к опасному участку дороги", "⚠️"),
                ("priority", "Знаки приоритета", "Устанавливают очередность проезда перекрестков", "🔽"),
                ("prohibitory", "Запрещающие знаки", "Вводят или отменяют ограничения движения", "⛔"),
                ("mandatory", "Предписывающие знаки", "Указывают обязательные направления движения", "➡️"),
                ("special", "Знаки особых предписаний", "Вводят особые режимы движения", "📌"),
                ("service", "Знаки сервиса", "Информируют о расположении объектов сервиса", "🏪"),
                ("information", "Информационные знаки", "Информируют о расположении населенных пунктов", "ℹ️"),
                ("additional", "Знаки дополнительной информации", "Уточняют действие других знаков", "📋"),
            ]
            cursor.executemany(
                "INSERT INTO quiz_categories (key, title, description, icon) VALUES (?, ?, ?, ?)",
                categories
            )
            print("✅ Категории загружены")

        conn.commit()
        conn.close()

    def get_category_title(self, category_key: str) -> str:
        """Получить название категории по ключу"""
        titles = {
            "warning": "Предупреждающие знаки",
            "priority": "Знаки приоритета",
            "prohibitory": "Запрещающие знаки",
            "mandatory": "Предписывающие знаки",
            "special": "Знаки особых предписаний",
            "service": "Знаки сервиса",
            "information": "Информационные знаки",
            "additional": "Знаки дополнительной информации"
        }
        return titles.get(category_key, category_key)

    # ==================== ПРОГРЕСС ====================

    def mark_category_visited(self, user_id: int, category_key: str) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO category_progress (user_id, category_key)
                VALUES (?, ?)
            """, (user_id, category_key))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False

    def get_visited_categories(self, user_id: int) -> set:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT category_key FROM category_progress WHERE user_id = ?", (user_id,))
            categories = {row[0] for row in cursor.fetchall()}
            conn.close()
            return categories
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return set()

    def mark_sign_viewed(self, user_id: int, sign_name: str) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO sign_progress (user_id, sign_name, times_viewed)
                VALUES (?, ?, 1)
                ON CONFLICT(user_id, sign_name)
                DO UPDATE SET times_viewed = times_viewed + 1, viewed_at = CURRENT_TIMESTAMP
            """, (user_id, sign_name))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False

    def get_signs_stats(self, user_id: int) -> Dict:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM sign_progress WHERE user_id = ?", (user_id,))
            signs_viewed = cursor.fetchone()[0]
            cursor.execute("SELECT SUM(times_viewed) FROM sign_progress WHERE user_id = ?", (user_id,))
            total_views = cursor.fetchone()[0] or 0
            conn.close()
            return {"signs_viewed": signs_viewed, "total_views": total_views}
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return {"signs_viewed": 0, "total_views": 0}

    def reset_progress(self, user_id: int) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM category_progress WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM sign_progress WHERE user_id = ?", (user_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False

    # ==================== СТАТИСТИКА ====================

    def save_quiz_session(self, user_id: int, category: str, total_questions: int,
                          correct_answers: int, duration_seconds: int) -> int:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            score_percentage = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
            now = datetime.now()
            cursor.execute("""
                INSERT INTO quiz_sessions
                (user_id, category, total_questions, correct_answers, score_percentage, start_time, end_time, duration_seconds)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_id, category, total_questions, correct_answers, score_percentage, now, now, duration_seconds))
            session_id = cursor.lastrowid
            cursor.execute("""
                INSERT INTO quiz_category_stats (user_id, category, total_questions, correct_answers)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, category)
                DO UPDATE SET total_questions = total_questions + ?, correct_answers = correct_answers + ?, last_updated = CURRENT_TIMESTAMP
            """, (user_id, category, total_questions, correct_answers, total_questions, correct_answers))
            cursor.execute("SELECT total_sessions, total_questions, total_correct, best_score, worst_score FROM quiz_user_stats WHERE user_id = ?", (user_id,))
            existing = cursor.fetchone()
            if existing:
                total_sessions = existing[0] + 1
                total_questions_all = existing[1] + total_questions
                total_correct_all = existing[2] + correct_answers
                best_score = max(existing[3], correct_answers)
                worst_score = min(existing[4], correct_answers) if existing[4] is not None else correct_answers
                average_score = (total_correct_all / total_questions_all) * 100 if total_questions_all > 0 else 0
                cursor.execute("""
                    UPDATE quiz_user_stats
                    SET total_sessions = ?, total_questions = ?, total_correct = ?, best_score = ?, worst_score = ?, average_score = ?, last_quiz_date = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                """, (total_sessions, total_questions_all, total_correct_all, best_score, worst_score, average_score, user_id))
            else:
                average_score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
                cursor.execute("""
                    INSERT INTO quiz_user_stats (user_id, total_sessions, total_questions, total_correct, best_score, worst_score, average_score, last_quiz_date)
                    VALUES (?, 1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (user_id, total_questions, correct_answers, correct_answers, correct_answers, average_score))
            conn.commit()
            conn.close()
            return session_id
        except Exception as e:
            print(f"Ошибка: {e}")
            return -1

    def save_quiz_answer(self, session_id: int, user_id: int, question_index: int,
                         question_text: str, user_answer: str, correct_answer: str, is_correct: bool):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO quiz_answers (session_id, user_id, question_index, question_text, user_answer, correct_answer, is_correct)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (session_id, user_id, question_index, question_text, user_answer, correct_answer, is_correct))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Ошибка: {e}")

    def get_user_statistics(self, user_id: int) -> Dict:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT total_sessions, total_questions, total_correct, best_score, worst_score, average_score, last_quiz_date
                FROM quiz_user_stats WHERE user_id = ?
            """, (user_id,))
            general = cursor.fetchone()
            cursor.execute("""
                SELECT category, total_questions, correct_answers, ROUND((correct_answers * 100.0 / total_questions), 1) as percentage
                FROM quiz_category_stats WHERE user_id = ? AND total_questions > 0 ORDER BY percentage DESC
            """, (user_id,))
            categories = cursor.fetchall()
            cursor.execute("""
                SELECT session_id, category, total_questions, correct_answers, score_percentage, duration_seconds, start_time
                FROM quiz_sessions WHERE user_id = ? ORDER BY start_time DESC LIMIT 5
            """, (user_id,))
            recent = cursor.fetchall()
            conn.close()
            result = {
                "total_sessions": general[0] if general else 0,
                "total_questions": general[1] if general else 0,
                "total_correct": general[2] if general else 0,
                "best_score": general[3] if general else 0,
                "worst_score": general[4] if general else 0,
                "average_score": general[5] if general else 0,
                "last_quiz_date": general[6] if general else None,
                "categories_stats": [],
                "recent_sessions": []
            }
            for cat in categories:
                result["categories_stats"].append({"category": cat[0], "total": cat[1], "correct": cat[2], "percentage": cat[3]})
            for s in recent:
                result["recent_sessions"].append({"session_id": s[0], "category": s[1], "total": s[2], "correct": s[3], "percentage": s[4], "duration": s[5], "date": s[6]})
            return result
        except Exception as e:
            print(f"Ошибка: {e}")
            return {"total_sessions": 0, "total_questions": 0, "total_correct": 0, "best_score": 0, "worst_score": 0, "average_score": 0, "last_quiz_date": None, "categories_stats": [], "recent_sessions": []}

    def get_quiz_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT session_id, category, total_questions, correct_answers, score_percentage, duration_seconds, start_time
                FROM quiz_sessions WHERE user_id = ? ORDER BY start_time DESC LIMIT ?
            """, (user_id, limit))
            rows = cursor.fetchall()
            conn.close()
            return [{"session_id": r[0], "category": r[1], "total": r[2], "correct": r[3], "percentage": r[4], "duration": r[5], "date": r[6]} for r in rows]
        except Exception as e:
            print(f"Ошибка: {e}")
            return []

    # ==================== ПОЛЬЗОВАТЕЛИ ====================

    def register_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
            exists = cursor.fetchone()
            if exists:
                cursor.execute("UPDATE users SET username = ?, first_name = ?, last_name = ?, last_active = CURRENT_TIMESTAMP WHERE user_id = ?", (username, first_name, last_name, user_id))
            else:
                cursor.execute("INSERT INTO users (user_id, username, first_name, last_name) VALUES (?, ?, ?, ?)", (user_id, username, first_name, last_name))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка: {e}")
            return False

    def get_user(self, user_id: int) -> Optional[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            conn.close()
            if row:
                return {"user_id": row[0], "username": row[1], "first_name": row[2], "last_name": row[3], "registered_at": row[4], "last_active": row[5], "is_active": row[6], "is_admin": row[7]}
            return None
        except Exception as e:
            print(f"Ошибка: {e}")
            return None

    def update_user_name(self, user_id: int, new_name: str) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET first_name = ? WHERE user_id = ?", (new_name, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка: {e}")
            return False

    def delete_user(self, user_id: int) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM category_progress WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM sign_progress WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM feedback WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM quiz_sessions WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM quiz_answers WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM quiz_category_stats WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM quiz_user_stats WHERE user_id = ?", (user_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка: {e}")
            return False

    def get_user_count(self) -> int:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception as e:
            print(f"Ошибка: {e}")
            return 0

    # ==================== ПОСЛЕДНИЙ ПРОСМОТРЕННЫЙ ЗНАК ====================

    def save_last_viewed_sign(self, user_id: int, category_key: str, sign_index: int) -> bool:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO last_viewed_sign (user_id, category_key, sign_index, viewed_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)", (user_id, category_key, sign_index))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка: {e}")
            return False

    def get_last_viewed_sign(self, user_id: int, category_key: str) -> int:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT sign_index FROM last_viewed_sign WHERE user_id = ? AND category_key = ?", (user_id, category_key))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else 0
        except Exception as e:
            print(f"Ошибка: {e}")
            return 0

    # ==================== ОБРАТНАЯ СВЯЗЬ ====================

    def save_feedback(self, user_id: int, username: str, user_name: str, message_text: str) -> int:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO feedback (user_id, username, user_name, message, status) VALUES (?, ?, ?, ?, 'new')", (user_id, username, user_name, message_text))
            feedback_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return feedback_id
        except Exception as e:
            print(f"Ошибка: {e}")
            return -1

    def get_feedback_list(self, status: str = None, limit: int = 50) -> List[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            if status:
                cursor.execute("SELECT id, user_id, username, user_name, message, status, created_at FROM feedback WHERE status = ? ORDER BY created_at DESC LIMIT ?", (status, limit))
            else:
                cursor.execute("SELECT id, user_id, username, user_name, message, status, created_at FROM feedback ORDER BY created_at DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            conn.close()
            return [{"id": r[0], "user_id": r[1], "username": r[2], "user_name": r[3], "message": r[4], "status": r[5], "created_at": r[6]} for r in rows]
        except Exception as e:
            print(f"Ошибка: {e}")
            return []