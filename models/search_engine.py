from typing import List, Optional, Dict, Set
from .sign_category import SignCategory
from typing import Optional


class SearchEngine:

    #Поиск дорожных знаков по ключевым словам.

    def __init__(self, signs: List):

        #Инициализация поискового движка.

        self.signs = signs
        print(f"✅ SearchEngine: инициализирован, индексировано {len(signs)} знаков")

    # ==================== ОСНОВНОЙ ПОИСК ====================

    def search_by_keyword(self, keyword: str, case_sensitive: bool = False) -> List:

        #Поиск знаков по ключевому слову в названии.

        if not keyword or not keyword.strip():
            return []

        keyword = keyword.strip()

        if not case_sensitive:
            keyword_lower = keyword.lower()
            return [sign for sign in self.signs if keyword_lower in sign.name.lower()]
        else:
            return [sign for sign in self.signs if keyword in sign.name]

    def get_sign_by_name(self, name: str, case_sensitive: bool = False) -> Optional[SignCategory]:

        #Поиск знака по точному совпадению названия.

        if not name:
            return None

        if not case_sensitive:
            name_lower = name.lower()
            for sign in self.signs:
                if sign.name.lower() == name_lower:
                    return sign
        else:
            for sign in self.signs:
                if sign.name == name:
                    return sign

        return None

    def search_by_category(self, category_key: str) -> List:

        #Поиск всех знаков в указанной категории.

        return [sign for sign in self.signs if sign.category == category_key]

    def search_by_multiple_keywords(self, keywords: List[str], case_sensitive: bool = False) -> List:

        #Поиск знаков по нескольким ключевым словам (AND - все слова должны совпасть).

        if not keywords:
            return []

        results = self.signs.copy()

        for keyword in keywords:
            keyword_results = self.search_by_keyword(keyword, case_sensitive)
            results = [sign for sign in results if sign in keyword_results]

        return results

    def search_by_any_keyword(self, keywords: List[str], case_sensitive: bool = False) -> List:

        #Поиск знаков по нескольким ключевым словам

        if not keywords:
            return []

        results = set()

        for keyword in keywords:
            keyword_results = self.search_by_keyword(keyword, case_sensitive)
            results.update(keyword_results)

        return list(results)

    # ==================== ПОИСК С ФИЛЬТРАЦИЕЙ ====================

    def search_in_category(self, category_key: str, keyword: str, case_sensitive: bool = False) -> List:

        #Поиск знаков в конкретной категории.

        category_signs = self.search_by_category(category_key)

        if not keyword:
            return category_signs

        if not case_sensitive:
            keyword_lower = keyword.lower()
            return [sign for sign in category_signs if keyword_lower in sign.name.lower()]
        else:
            return [sign for sign in category_signs if keyword in sign.name]

    # ==================== СТАТИСТИКА ПОИСКА ====================

    def get_search_stats(self, keyword: str) -> Dict:

        #Получить статистику по поисковому запросу.

        results = self.search_by_keyword(keyword)

        # Группировка по категориям
        categories = {}
        for sign in results:
            cat_title = sign._get_category_title()
            if cat_title not in categories:
                categories[cat_title] = 0
            categories[cat_title] += 1

        return {
            'total': len(results),
            'categories': categories,
            'keyword': keyword
        }

    # ==================== ФОРМАТИРОВАНИЕ РЕЗУЛЬТАТОВ ====================

    def highlight_keyword(self, text: str, keyword: str, case_sensitive: bool = False) -> str:

        #Подсветить ключевое слово в тексте (обернуть в ** **).

        if not keyword:
            return text

        if not case_sensitive:
            keyword_lower = keyword.lower()
            text_lower = text.lower()

            result = []
            last_pos = 0
            pos = text_lower.find(keyword_lower)

            while pos != -1:
                result.append(text[last_pos:pos])
                result.append(f"**{text[pos:pos + len(keyword)]}**")
                last_pos = pos + len(keyword)
                pos = text_lower.find(keyword_lower, last_pos)

            result.append(text[last_pos:])
            return ''.join(result)
        else:
            return text.replace(keyword, f"**{keyword}**")

    def format_search_results(self, results: List, keyword: str, limit: int = 20) -> str:

        #Форматировать результаты поиска для отправки пользователю.

        if not results:
            return f"❌ По запросу '{keyword}' ничего не найдено."

        stats = self.get_search_stats(keyword)

        text = f"🔍 **Результаты поиска по запросу:** '{keyword}'\n\n"
        text += f"📊 **Найдено знаков:** {stats['total']}\n\n"

        # Показываем распределение по категориям
        if stats['categories']:
            text += "**📂 Распределение по категориям:**\n"
            for cat, count in stats['categories'].items():
                text += f"   • {cat}: {count}\n"
            text += "\n"

        # Список найденных знаков
        text += "**📋 Найденные знаки:**\n"

        for i, sign in enumerate(results[:limit], 1):
            highlighted_name = self.highlight_keyword(sign.name, keyword)
            text += f"{i}. {highlighted_name}\n"

        if len(results) > limit:
            text += f"\n... и ещё {len(results) - limit} знаков."

        return text

    def format_short_results(self, results: List, limit: int = 10) -> str:

        #Форматировать краткие результаты поиска.

        if not results:
            return "❌ Ничего не найдено."

        text = ""
        for i, sign in enumerate(results[:limit], 1):
            text += f"{i}. {sign.name}\n"

        if len(results) > limit:
            text += f"\n... и ещё {len(results) - limit} знаков."

        return text

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def get_all_keywords(self) -> Set[str]:

        #Получить все уникальные слова из названий знаков.

        keywords = set()

        for sign in self.signs:
            words = sign.name.lower().split()
            keywords.update(words)

        return keywords

    def suggest_correction(self, keyword: str, max_suggestions: int = 3) -> List[str]:

        #Предложить исправление для возможной опечатки.

        # Простая проверка: ищем слова, начинающиеся так же
        keyword_lower = keyword.lower()
        suggestions = []

        for sign in self.signs:
            words = sign.name.lower().split()
            for word in words:
                if word.startswith(keyword_lower) and word != keyword_lower:
                    if word not in suggestions:
                        suggestions.append(word)
                # Проверка на опечатку в 1 символ
                elif len(word) > 2 and len(keyword_lower) > 2:
                    if self._is_similar(word, keyword_lower):
                        if word not in suggestions:
                            suggestions.append(word)

        return suggestions[:max_suggestions]

    def _is_similar(self, word1: str, word2: str) -> bool:

        #Проверить, похожи ли два слова (возможная опечатка).

        # Если длина отличается больше чем на 2 символа - не похожи
        if abs(len(word1) - len(word2)) > 2:
            return False

        # Подсчитываем количество отличающихся символов
        differences = 0
        min_len = min(len(word1), len(word2))

        for i in range(min_len):
            if word1[i] != word2[i]:
                differences += 1

        # Добавляем разницу в длине
        differences += abs(len(word1) - len(word2))

        return differences <= 2