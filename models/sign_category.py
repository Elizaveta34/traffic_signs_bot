import os
from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple


@dataclass
class Category:
    #Класс для хранения категории знаков
    key: str          # ключ категории (warning, priority, prohibitory)
    title: str        # название категории (Предупреждающие знаки)
    description: str  # описание категории
    icon: str = "📚"  # иконка категории

    def get_display_name(self) -> str:
        #Получить отображаемое название с иконкой
        return f"{self.icon} {self.title}"


@dataclass
class Sign:

    # Основная информация
    id: int = 0                      # ID знака
    name: str = ""                   # название знака
    category: str = ""               # категория (warning, priority, prohibitory...)
    description: str = ""            # описание знака
    image_path: str = ""             # путь к изображению

    # Для викторины
    options: List[str] = None        # варианты ответов для теста
    explanation: str = None          # пояснение


    def __post_init__(self):
        #Инициализация после создания объекта
        if self.options is None:
            self.options = []

    def get_full_info(self) -> str:

        #Получить полную информацию о знаке для показа пользователю.

        info = f"📌 *{self.name}*\n\n"
        info += f"📂 Категория: {self._get_category_title()}\n"
        info += f"📝 Описание: {self.description}\n"

        return info

    def get_quiz_question(self) -> dict:

        #Получить вопрос для викторины.

        return {
            "id": self.id,
            "image_path": self.image_path,
            "correct_answer": self.name,
            "options": self.options,
            "category": self.category,
            "explanation": self.explanation or self.description
        }

    def _get_category_title(self) -> str:
        #Получить название категории
        categories = {
            "warning": "Предупреждающие знаки",
            "priority": "Знаки приоритета",
            "prohibitory": "Запрещающие знаки",
            "mandatory": "Предписывающие знаки",
            "special": "Знаки особых предписаний",
            "service": "Знаки сервиса",
            "information": "Информационные знаки",
            "additional": "Знаки дополнительной информации"
        }
        return categories.get(self.category, self.category)


class SignCategory:

    #Класс для хранения и управления всеми знаками.

    def __init__(self, images_base_path: str):

        #Инициализация хранилища знаков.

        self.images_base_path = images_base_path
        self.signs: List[Sign] = []
        self.categories: List[Category] = []
        self._load_categories()
        self._load_signs()
        print(f"✅ SignCategory: загружено {len(self.signs)} знаков, {len(self.categories)} категорий")

    # ==================== ЗАГРУЗКА КАТЕГОРИЙ ====================

    def _load_categories(self):
        #Загружает список категорий
        self.categories = [
            Category("warning", "Предупреждающие знаки", "Предупреждают о приближении к опасному участку дороги", "⚠️"),
            Category("priority", "Знаки приоритета", "Устанавливают очередность проезда перекрестков", "🔽"),
            Category("prohibitory", "Запрещающие знаки", "Вводят или отменяют ограничения движения", "⛔"),
            Category("mandatory", "Предписывающие знаки", "Указывают обязательные направления движения", "➡️"),
            Category("special", "Знаки особых предписаний", "Вводят особые режимы движения", "📌"),
            Category("service", "Знаки сервиса", "Информируют о расположении объектов сервиса", "🏪"),
            Category("information", "Информационные знаки", "Информируют о расположении населенных пунктов", "ℹ️"),
            Category("additional", "Знаки дополнительной информации", "Уточняют действие других знаков", "📋"),
        ]

    # ==================== ЗАГРУЗКА ЗНАКОВ ====================

    def _load_signs(self):
        #Загружает знаки из файловой системы
        signs_data = [
            {
                "category": "warning",
                "folder": os.path.join(self.images_base_path, "warning1/"),
                "description": "Предупреждают о приближении к опасному участку дороги",
                "items": [
                    ("Железнодорожный переезд со шлагбаумом", "znak-1-1-zheleznodorozhnyj-pereezd-so-shlagbaumom.png"),
                    ("Железнодорожный переезд без шлагбаума", "znak-1-2-zheleznodorozhnyj-pereezd-bez-shlagbauma.png"),
                    ("Однопутная железная дорога", "znak-1-3-1-odnoputnaya-zheleznaya-doroga.png"),
                    ("Многопутная железная дорога", "znak-1-3-2-mnogoputnaya-zheleznaya-doroga.png"),
                    ("Приближение к железному переезду", "znak-1-4-priblizhenie-k-zheleznodorozhnomu-pereezdu.png"),
                    ("Пересечение с трамвайной линией", "znak-1-5-peresechenie-s-tramvajnoj-liniej.png"),
                    ("Пересечение равнозначных дорог", "znak-1-6-peresechenie-ravnoznachnykh-dorog.png"),
                    ("Пересечение с круговым движением", "znak-1-7-peresechenie-s-krugovym-dvizheniem.png"),
                    ("Светофорное регулирование", "znak-1-8-svetofornoe-regulirovanie.png"),
                    ("Разводной мост", "znak-1-9-razvodnoj-most.png"),
                    ("Выезд на набережную", "znak-1-10-vyezd-na-naberezhnuyu.png"),
                    ("Опасный поворот", "znak-1-11-1-opasnyj-povorot.png"),
                    ("Опасные повороты", "znak-1-12-1-opasnye-povoroty.png"),
                    ("Крутой спуск", "znak-1-13-krutoj-spusk.png"),
                    ("Крутой подъем", "znak-1-14-krutoj-podem.png"),
                    ("Скользкая дорога", "znak-1-15-skolzkaya-doroga.png"),
                    ("Неровная дорога", "znak-1-16-nerovnaya-doroga.png"),
                    ("Искусственная неровность", "znak-1-17-iskusstvennaya-nerovnost.png"),
                    ("Выброс гравия", "znak-1-18-vybros-graviya.png"),
                    ("Опасная обочина", "znak-1-19-opasnaya-obochina.png"),
                ]
            },
            {
                "category": "priority",
                "folder": os.path.join(self.images_base_path, "priority/"),
                "description": "Устанавливают очередность проезда перекрестков",
                "items": [
                    ("Главная дорога", "znak-2-1-glavnaya-doroga.png"),
                    ("Конец главной дороги", "znak-2-2-konec-glavnoj-dorogi.png"),
                    ("Пересечение со второстепенной дорогой", "znak-2-3-1-peresechenie-so-vtorostepennoj-dorogoj.png"),
                    ("Примыкание второстепенной дороги", "znak-2-3-2-primykanie-vtorostepennoj-dorogi.png"),
                    ("Уступи дорогу", "znak-2-4-ustupi-dorogu.png"),
                    ("Движение без остановки запрещено", "znak-2-5-dvizhenie-bez-ostanovki-zapreshcheno.png"),
                    ("Преимущество встречного движения", "znak-2-6-preimushchestvo-vstrechnogo-dvizheniya.png"),
                    ("Преимущество перед встречным движением", "znak-2-7-preimushchestvo-pered-vstrechnym-dvizheniem.png"),
                ]
            },
            {
                "category": "prohibitory",
                "folder": os.path.join(self.images_base_path, "prohibitory/"),
                "description": "Вводят или отменяют ограничения движения",
                "items": [
                    ("Въезд запрещен", "znak-3-1-vezd-zapreshchen.png"),
                    ("Движение запрещено", "znak-3-2-dvizhenie-zapreshcheno.png"),
                    ("Движение механических транспортных средств запрещено", "znak-3-3-dvizhenie-mekhanicheskikh-transportnykh-sredstv-zapreshcheno.png"),
                    ("Движение грузовых автомобилей запрещено", "znak-3-4-dvizhenie-gruzovykh-avtomobilej-zapreshcheno.png"),
                    ("Движение мотоциклов запрещено", "znak-3-5-dvizhenie-motociklov-zapreshcheno.png"),
                    ("Движение тракторов запрещено", "znak-3-6-dvizhenie-traktorov-zapreshcheno.png"),
                    ("Движение с прицепом запрещено", "znak-3-7-dvizhenie-s-pricepom-zapreshcheno.png"),
                    ("Движение гужевых повозок запрещено", "znak-3-8-dvizhenie-guzhevykh-povozok-zapreshcheno.png"),
                    ("Движение велосипедов запрещено", "znak-3-9-dvizhenie-velosipedov-zapreshcheno.png"),
                    ("Движение пешеходов запрещено", "znak-3-10-dvizhenie-peshekhodov-zapreshcheno.png"),
                    ("Ограничение массы", "znak-3-11-ogranichenie-massy.png"),
                    ("Ограничение высоты", "znak-3-13-ogranichenie-vysoty.png"),
                    ("Ограничение ширины", "znak-3-14-ogranichenie-shiriny.png"),
                    ("Ограничение длины", "znak-3-15-ogranichenie-dliny.png"),
                    ("Ограничение минимальной дистанции", "znak-3-16-ogranichenie-minimalnoj-distancii.png"),
                    ("Обгон запрещен", "znak-3-20-obgon-zapreshchen.png"),
                    ("Ограничение максимальной скорости", "znak-3-24-ogranichenie-maksimalnoj-skorosti.png"),
                    ("Остановка запрещена", "znak-3-27-ostanovka-zapreshchena.png"),
                    ("Стоянка запрещена", "znak-3-28-stoyanka-zapreshchena.png"),
                ]
            },
            {
                "category": "mandatory",
                "folder": os.path.join(self.images_base_path, "mandatory/"),
                "description": "Указывают обязательные направления движения",
                "items": [
                    ("Движение прямо", "znak-4-1-1-dvizhenie-pryamo.png"),
                    ("Движение направо", "4-1-2.png"),
                    ("Движение налево", "4-1-3.png"),
                    ("Движение прямо или направо", "4-1-4.png"),
                    ("Движение прямо или налево", "4-1-5.png"),
                    ("Движение налево или направо", "4-1-6.png"),
                    ("Объезд препятствия справа", "znak-4-2-1-obezd-prepyatstviya-sprava.png"),
                    ("Объезд препятствия слева", "4-2-2.png"),
                    ("Объезд препятствия справа или слева", "4-2-3.png"),
                    ("Круговое движение", "znak-4-3-krugovoe-dvizhenie.png"),
                    ("Велосипедная дорожка", "znak-4-4-velosipednaya-dorozhka.png"),
                    ("Конец велосипедной дорожки", "4-4-2.png"),
                    ("Пешеходная дорожка", "znak-4-5-peshekhodnaya-dorozhka.png"),
                    ("Пешеходная и велосипедная дорожка с совмещенным движением", "4-4-3.png"),
                    ("Конец пешеходной и велосипедной дорожки с совмещенным движением", "4-4-41.png"),
                    ("Пешеходная и велосипедная дорожка с разделением движения", "4-4-4.png"),
                    ("Конец пешеходной и велосипедной дорожки с разделением движения", "4-5-2.png"),
                    ("Ограничение минимальной скорости", "znak-4-6-ogranichenie-minimalnoj-skorosti.png"),
                    ("Конец зоны ограничения минимальной скорости", "znak-4-7-konec-ogranicheniya-minimalnoj-skorosti.png"),
                    ("Направление движения транспортных средств с опасными грузами", "4-8-2.png"),
                ]
            },
            {
                "category": "special",
                "folder": os.path.join(self.images_base_path, "special/"),
                "description": "Вводят особые режимы движения",
                "items": [
                    ("Автомагистраль", "znak-5-1-avtomagistral.png"),
                    ("Конец автомагистрали", "znak-5-2-konec-avtomagistrali.png"),
                    ("Дорога для автомобилей", "znak-5-3-doroga-dlya-avtomobilej.png"),
                    ("Конец дороги для автомобилей", "znak-5-4-konec-dorogi-dlya-avtomobilej.png"),
                    ("Дорога с односторонним движением", "znak-5-5-doroga-s-odnostoronnim-dvizheniem.png"),
                    ("Конец дороги с односторонним движением", "znak-5-6-konec-dorogi-s-odnostoronnim-dvizheniem.png"),
                    ("Выезд на дорогу с односторонним движением", "5-7-2.png"),
                    ("Реверсивное движение", "znak-5-8-reversivnoe-dvizhenie.png"),
                    ("Конец реверсивного движения", "znak-5-9-konec-reversivnogo-dvizheniya.png"),
                    ("Выезд на дорогу с реверсивным движением", "znak-5-10-vyezd-na-dorogu-s-reversivnym-dvizheniem.png"),
                    ("Дорога с полосой для маршрутных транспортных средств", "znak-5-11-doroga-s-polosoj-dlya-marshrutnykh-transportnykh-sredstv.png"),
                    ("Дорога с полосой для велосипедистов", "5-11-2.png"),
                    ("Конец дороги с полосой для маршрутных транспортных средств", "znak-5-12-konec-dorogi-s-polosoj-dlya-marshrutnykh-transportnykh-sredstv.png"),
                    ("Конец дороги с полосой для велосипедистов", "5-12-2.png"),
                    ("Выезд на дорогу с полосой для маршрутных транспортных средств","5-13-1.png"),
                    ("Выезд на дорогу с полосой для велосипедистов", "5-13-4.png"),
                    ("Полоса для маршрутных транспортных средств","znak-5-14-polosa-dlya-marshrutnykh-transportnykh-sredstv.png"),
                    ("Полоса для велосипедистов", "5-14-2.png"),
                    ("Конец полосы для маршрутных транспортных средств", "znak-5-15-konec-polosy-dlya-marshrutnykh-transportnykh-sredstv.png"),
                    ("Конец полосы для велосипедистов","5-15-4.png"),
                    ("Направления движения по полосам","znak-5-15-1-napravleniya-dvizheniya-po-polosam.png"),
                    ("Направления движения по полосе","5-15-2.png"),
                    ("Начало полосы","5-15-3.png"),
                    ("Начало полосы","5-15-5.png"),
                    ("Конец полосы","5-15-6.png"),
                    ("Направление движения по полосам","5-15-7.png"),
                    ("Число полос","5-15-8.png"),
                    (" Начало полос","5-15-9.png"),
                    ("Место остановки автобуса и (или) троллейбуса","znak-5-16-mesto-ostanovki-avtobusa-i-trollejbusa.png"),
                    ("Место остановки трамвая","znak-5-17-mesto-ostanovki-tramvaya.png"),
                    ("Место стоянки легковых такси","znak-5-18-mesto-stoyanki-legkovykh-taksi.png"),
                    ("Пешеходный переход","znak-5-19-1-peshekhodnyj-perekhod.png"),
                    ("Искусственная неровность","znak-5-20-iskusstvennaya-nerovnost.png"),
                    ("Жилая зона","znak-5-21-zhilaya-zona.png"),
                    ("Конец жилой зоны","znak-5-22-konec-zhiloj-zony.png"),
                    ("Начало населенного пункта","5-23-1.png"),
                    ("Конец населенного пункта","5-23-2.png"),
                    ("Начало населенного пункта","znak-5-25-nachalo-naselennogo-punkta.png"),
                    ("Конец населенного пункта","5-25-2.png"),
                    ("Зона с ограничением стоянки","znak-5-27-zona-s-ogranicheniem-stoyanki.png"),
                    ("Конец зоны с ограничением стоянки","znak-5-28-konec-zony-s-ogranicheniem-stoyanki.png"),
                    ("Зона регулируемой стоянки","5-29-1.png"),
                    ("Конец зоны регулируемой стоянки","5-29-2.png"),
                    ("Зона с ограничением максимальной скорости","znak-5-31-zona-s-ogranicheniem-maksimalnoj-skorosti.png"),
                    ("Конец зоны с ограничением максимальной скорости","znak-5-32-konec-zony-s-ogranicheniem-skorosti.png"),
                    ("Пешеходная зона","znak-5-33-peshekhodnaya-zona.png"),
                    (" Конец пешеходной зоны","znak-5-34-konec-peshekhodnoj-zony.png"),
                    ("Зона с ограничением экологического класса механических транспортных средств","znak-5-35-zona-s-ogranicheniem-ehkologicheskogo-klassa.png"),
                    ("Конец зоны с ограничением экологического класса механических транспортных средств","5-36.png"),
                    ("Зона с ограничением экологического класса по видам транспортных средств","5-37.png"),
                    ("Конец зоны с ограничением экологического класса по видам транспортных средств","5-38.png"),
                    ("Велосипедная зона","5-39.png"),
                    ("Конец велосипедной зоны","5-40.png"),
                    ("Зона с ограничением остановки","5-41.png"),
                    ("Конец зоны с ограничением остановки","5-42.png"),
                ]
            },
            {
                "category":"information",
                "folder": os.path.join(self.images_base_path, "information/"),
                "description": "Информируют о особенностях движения",
                "items":[
                    ("Общие ограничения максимальной скорости","znak-6-1-obshchie-ogranicheniya-maksimalnoj-skorosti.png"),
                    ("Рекомендуемая скорость","znak-6-2-rekomenduemaya-skorost.png"),
                    ("Рекомендуемая скорость при проезде искусственной неровности","6-2-1.png"),
                    ("Место для разворота","znak-6-3-1-mesto-dlya-razvorota.png"),
                    ("Зона для разворота","6-3-2.png"),
                    ("Парковка (парковочное место)","6-4.png"),
                    ("Полоса аварийной остановки","znak-6-5-polosa-dlya-avarijnoj-ostanovki.png"),
                    ("Подземный пешеходный переход","znak-6-6-podzemnyj-peshekhodnyj-perekhod.png"),
                    ("Надземный пешеходный переход","znak-6-7-nadzemnyj-peshekhodnyj-perekhod.png"),
                    ("Тупик","6-8.png"),
                    ("Предварительный указатель направлений","6-9.png"),
                    ("Предварительный указатель направления","6-9-2.png"),
                    ("Схема движения","6-9-3.png"),
                    ("Указатель направлений","6-10.png"),
                    ("Наименование объекта","6-11.png"),
                    ("Указатель расстояний","znak-6-12-ukazatel-rasstoyanij.png"),
                    ("Километровый знак","znak-6-13-kilometrovyj-znak.png"),
                    ("Номер маршрута","znak-6-14-1-nomer-marshruta.png"),
                    ("Направление движения для грузовых автомобилей","6-15.png"),
                    ("Стоп-линия","6-16.png"),
                    ("Схема объезда","znak-6-17-skhema-obezda.png"),
                    ("Направление объезда","znak-6-18-1-napravlenie-obezda.png"),
                    ("Предварительный указатель перестроения на другую проезжую часть","6-19.png"),
                ]
            },
            {
                "category":"service",
                "folder": os.path.join(self.images_base_path, "service/"),
                "description":"Информируют о расположении объектов сервиса",
                "items":[
                    ("Пункт первой медицинской помощи","znak-7-1-punkt-pervoj-medicinskoj-pomoshchi.png"),
                    ("Больница","znak-7-2-bolnica.png"),
                    ("Автозаправочная станция","znak-7-3-avtozapravochnaya-stanciya.png"),
                    ("Техническое обслуживание автомобилей","znak-7-4-tekhnicheskoe-obsluzhivanie-avtomobilej.png"),
                    ("Мойка автомобилей","znak-7-5-mojka-avtomobilej.png"),
                    ("Телефон","znak-7-6-telefon.png"),
                    ("Пункт питания","znak-7-7-punkt-pitaniya.png"),
                    ("Питьевая вода","znak-7-8-pitevaya-voda.png"),
                    ("Гостиница или мотель","znak-7-9-gostinica-ili-motel.png"),
                    ("Кемпинг","znak-7-10-kemping.png"),
                    ("Место отдыха","znak-7-11-mesto-otdykha.png"),
                    ("Пост дорожно-патрульной службы","znak-7-12-post-dorozhno-patrulnoj-sluzhby.png"),
                    ("Полиция","znak-7-13-policiya.png"),
                    ("Пункт контроля международных перевозок","znak-7-14-punkt-kontrolya-mezhdunarodnykh-perevozok.png"),
                    ("Радиоинформация","znak-7-15-radioinformaciya.png"),
                    ("Зона связи с аварийными службами","znak-7-16-zona-svyazi-s-avarijnymi-sluzhbami.png"),
                    ("Бассейн или пляж","znak-7-17-bassejn-ili-plyazh.png"),
                    ("Туалет","znak-7-18-tualet.png"),
                    ("Автозаправочная станция с возможностью зарядки электромобилей","7-21.png"),
                ]
            },
            {
                "category":"additional",
                "folder": os.path.join(self.images_base_path,"additional/"),
                "description":"Уточняют действие других знаков",
                "items":[
                    ("Расстояние до объекта или места действия основной таблички","znak-8-1-1-rasstoyanie-do-obekta-ili-mesta-dejstviya-osnovnoj-tablichki.png"),
                    ("Расстояние до стоп-линии и знака «Стоп»","znak-8-1-2-rasstoyanie-do-stop-linii-i-znaka-stop.png"),
                    ("Объект расположен по направлению стрелки","8-1-3.png"),
                    ("Протяженность зоны действия знака","znak-8-2-1-protyazhennost-zony-dejstviya-znaka.png"),
                    ("Протяженность зоны действия в обе стороны","znak-8-2-2-protyazhennost-zony-dejstviya-v-obe-storony.png"),
                    ("Начало или конец зоны действия","znak-8-2-3-nachalo-ili-konec-zony-dejstviya.png"),
                    ("Область, на которую распространяется основной знак","znak-8-2-4-oblast-na-kotoruyu-rasprostranyaetsya-osnovnoj-znak.png"),
                    ("Зона действия направо","znak-8-2-5-zona-dejstviya-napravo.png"),
                    ("Зона действия налево","znak-8-2-6-zona-dejstviya-nalevo.png"),
                    ("Направление действия","8-3-3.png"),
                    ("Распространяется на грузовики","znak-8-4-1-rasprostranyaetsya-na-gruzoviki.png"),
                    ("Для тяжелых или крупногабаритных грузовиков","znak-8-4-2-dlya-tyazhelykh-ili-krupnogabaritnykh-gruzovikov.png"),
                    ("Для легковушек категории «В»","znak-8-4-3-dlya-legkovushek-kategorii-v.png"),
                    ("Для маршрутных ТС","znak-8-4-4-dlya-marshrutnykh-ts.png"),
                    ("Для тракторов и самоходных машин","znak-8-4-5-dlya-traktorov-i-samokhodnykh-mashin.png"),
                    ("Для мотоциклов и мопедов","znak-8-4-6-dlya-motociklov-i-mopedov.png"),
                    ("Для велосипедов","znak-8-4-7-dlya-velosipedov.png"),
                    ("Для транспорта, перевозящего опасные грузы","znak-8-4-8-dlya-transporta-perevozyashchego-opasnye-gruzy.png"),
                    ("Кроме вида транспортных средства","8-44.png"),
                    ("Субботние, воскресные и праздничные дни","znak-8-5-1-dejstvuet-v-subbotnie-voskresnye-i-prazdnichnye-dni.png"),
                    ("Рабочие дни","znak-8-5-2-dejstvuet-v-rabochie-dni.png"),
                    ("Дни недели","znak-8-5-3-ukazany-konkretnye-dni-dejstviya.png"),
                    ("Время действия","znak-8-5-4-ustanovleny-chasy-dejstviya.png"),
                    ("Время действия","8-5-7.png"),
                    ("Способ постановки транспортного средства на стоянку","8-6-9.png"),
                    ("Стоянка с неработающим двигателем","znak-8-7-stoyanka-s-rabotayushchim-dvigatelem-zapreshchena.png"),
                    ("Платные услуги","znak-8-8-platnaya-parkovka.png"),
                    ("Ограничение продолжительности стоянки","znak-8-9-1-ogranichivaet-vremya-stoyanki.png"),
                    ("Стоянка только для владельцев парковочных разрешений","znak-8-9-2-v-ehtom-meste-mogut-ostanavlivatsya-tolko-avto-so-specialnym-razresheniem-ot-mestnykh-vlastej.png"),
                    ("Стоянка только транспортных средств дипломатического корпуса","znak-8-9-3-parkovka-prednaznachena-tolko-dlya-mashin-konsulstv.png"),
                    ("Место для осмотра автомобилей","znak-8-10-mesto-dlya-osmotra-avto.png"),
                    ("Ограничение разрешенной максимальной массы","znak-8-11-ogranichenie-po-maksimalnoj-masse.png"),
                    ("Опасная обочина","znak-8-12-opasnaya-obochina.png"),
                    ("Направление главной дороги","znak-8-13-napravlenie-glavnoj-dorogi.png"),
                    ("Полоса движения","znak-8-14-polosa-dvizheniya.png"),
                    ("Слепые пешеходы","znak-8-15-slepye-peshekhody.png"),
                    ("Влажное покрытие","znak-8-16-vlazhnoe-pokrytie.png"),
                    ("Глухие пешеходы","8-15-1.png"),
                    ("Инвалиды","8-17.png"),
                    ("Кроме инвалидов","8-18.png"),
                    ("Класс опасного груза","8-19.png"),
                    ("Тип тележки транспортного средства","8-20.png"),
                    ("Вид маршрутного транспортного средства","8-21.png"),
                    ("Препятствие","8-22.png"),
                    ("Работает эвакуатор","8-23.png"),
                ]

            },
        ]

        sign_id = 1
        for category_group in signs_data:
            category = category_group["category"]
            folder = category_group["folder"]
            category_description = category_group["description"]
            items = category_group["items"]

            if not os.path.exists(folder):
                print(f"⚠️ SignCategory: папка не существует - {folder}")
                continue

            for item in items:
                # Проверяем формат элемента (словарь или кортеж)
                if isinstance(item, dict):
                    # Новый формат - словарь с уникальным описанием
                    name = item["name"]
                    filename = item["filename"]
                    sign_description = item.get("description", category_description)
                else:
                    # Старый формат - кортеж (name, filename)
                    name, filename = item
                    sign_description = category_description

                full_path = os.path.join(folder, filename)
                if os.path.exists(full_path):
                    self.signs.append(Sign(
                        id=sign_id,
                        name=name,
                        category=category,
                        description=sign_description,
                        image_path=full_path
                    ))
                    sign_id += 1
                else:
                    print(f"⚠️ SignCategory: файл не найден - {filename}")

        print(f"✅ SignCategory: загружено {len(self.signs)} знаков")

    # ==================== ПОЛУЧЕНИЕ ДАННЫХ ====================

    def get_all_categories(self) -> List[Category]:

        #Получить список всех категорий.

        return self.categories

    def get_category_by_key(self, key: str) -> Optional[Category]:

        #Получить категорию по ключу.

        for category in self.categories:
            if category.key == key:
                return category
        return None

    def get_all_signs(self) -> List[Sign]:

        #Получить список всех знаков.

        return self.signs

    def get_signs_by_category(self, category_key: str) -> List[Sign]:

        #Получить знаки по категории.

        return [sign for sign in self.signs if sign.category == category_key]

    def get_sign_by_index(self, category_key: str, index: int) -> Optional[Sign]:

        #Получить знак по индексу в категории.

        signs = self.get_signs_by_category(category_key)
        if 0 <= index < len(signs):
            return signs[index]
        return None

    def total_signs_in_category(self, category_key: str) -> int:

        #Получить количество знаков в категории.

        return len(self.get_signs_by_category(category_key))

    def get_sign_by_id(self, sign_id: int) -> Optional[Sign]:

        #Получить знак по ID.

        for sign in self.signs:
            if sign.id == sign_id:
                return sign
        return None

    def get_sign_by_name(self, name: str, case_sensitive: bool = False) -> Optional[Sign]:

        #Получить знак по названию.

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

    def get_signs_count(self) -> int:

        #Получить общее количество знаков.

        return len(self.signs)

    def get_categories_count(self) -> int:

        #Получить количество категорий.

        return len(self.categories)