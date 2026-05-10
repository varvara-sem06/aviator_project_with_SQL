# ✈️ Система мониторинга воздушного пространства

## 📌 Описание проекта

Проект собирает данные о самолётах, находящихся в воздушном пространстве выбранных стран, используя открытые API:

- **Nominatim API** — для получения географических координат (bounding box) стран
- **OpenSky API** — для получения данных о самолётах в реальном времени

Данные сохраняются в PostgreSQL, после чего доступны для анализа через класс `DBManager`.

---

## 🏗️ Технологии

- Python 3.8+
- PostgreSQL
- psycopg2-binary
- requests
- flake8, pylint, black, isort (линтеры)

---

## 📁 Структура проекта
aviator_projet_sql/
│
├── sql/
│ └── create_tables.sql # SQL для создания таблиц
│
├── src/
│ ├── init.py
│ ├── config.py # Настройки БД и список стран
│ ├── nominatim_client.py # Клиент Nominatim API
│ ├── opensky_client.py # Клиент OpenSky API
│ ├── db_manager.py # Работа с PostgreSQL
│ └── main.py # Главный скрипт
│
├── .flake8 # Конфиг flake8
├── .gitignore
├── requirements.txt
└── README.md


## 📊 Методы DBManager
Метод	Описание
get_countries_and_aeroplanes_count()	Список стран и количество самолётов над ними
get_all_aeroplanes()	Список всех воздушных судов
get_avg_speed()	Средняя скорость самолётов (м/с)
get_aeroplanes_with_higher_speed()	Самолёты со скоростью выше средней
get_aeroplanes_with_keyword(keyword)	Самолёты с заданным словом в позывном
get_statistics()	Общая статистика по данным